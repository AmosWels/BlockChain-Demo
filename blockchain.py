import hashlib
import json
import os
import time
from dataclasses import dataclass, asdict
from typing import Any, Dict, List, Optional


def _json_dumps_stable(obj: Any) -> str:
    return json.dumps(
        obj,
        sort_keys=True,
        separators=(",", ":"),
        ensure_ascii=False,
    )


def _json_dumps_pretty(obj: Any) -> str:
    return json.dumps(obj, sort_keys=True, indent=2, ensure_ascii=False)


@dataclass
class Block:
    index: int
    timestamp: float
    record: Dict[str, Any]
    previous_hash: str
    nonce: int = 0
    hash: str = ""

    def compute_hash(self) -> str:
        payload = {
            "index": self.index,
            "timestamp": self.timestamp,
            "record": self.record,
            "previous_hash": self.previous_hash,
            "nonce": self.nonce,
        }
        block_string = _json_dumps_stable(payload)
        return hashlib.sha256(block_string.encode("utf-8")).hexdigest()

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)

    @staticmethod
    def from_dict(d: Dict[str, Any]) -> "Block":
        b = Block(
            index=int(d["index"]),
            timestamp=float(d["timestamp"]),
            record=dict(d["record"]),
            previous_hash=str(d["previous_hash"]),
            nonce=int(d.get("nonce", 0)),
            hash=str(d.get("hash", "")),
        )
        return b


class EGovBlockchain:
    """
    Mini e-governance public-record blockchain:
    - Proof-of-Work mining (difficulty = leading zeros)
    - JSON persistence (data/chain.json) to demonstrate tamper detection
    """

    def __init__(
        self,
        difficulty: int = 2,
        storage_path: str = "data/chain.json",
    ):
        self.difficulty = max(1, int(difficulty))
        self.storage_path = storage_path
        self.chain: List[Block] = []
        self._last_mtime: Optional[float] = None
        self._last_load_error: Optional[str] = None

        loaded = self._load_chain()
        if not loaded:
            self.chain = [self._create_genesis_block()]
            self._save_chain()

    def _create_genesis_block(self) -> Block:
        genesis = Block(
            index=0,
            timestamp=time.time(),
            record={
                "record_type": "genesis",
                "note": "Genesis Public Record",
            },
            previous_hash="0",
        )
        genesis.hash = self._mine_hash(genesis)
        return genesis

    def _mine_hash(self, block: Block) -> str:
        prefix = "0" * self.difficulty
        block.nonce = 0
        while True:
            h = block.compute_hash()
            if h.startswith(prefix):
                return h
            block.nonce += 1

    def add_record(self, record: Dict[str, Any]) -> Block:
        self._maybe_reload()
        if self._last_load_error:
            raise ValueError(
                "Cannot add record: storage load error: "
                f"{self._last_load_error}"
            )

        previous = self.chain[-1]
        block = Block(
            index=len(self.chain),
            timestamp=time.time(),
            record=record,
            previous_hash=previous.hash,
        )
        block.hash = self._mine_hash(block)
        self.chain.append(block)
        self._save_chain()
        return block

    def verify_chain(self) -> Dict[str, Any]:
        """
        Returns a detailed result for better classroom demos.
        """
        self._maybe_reload()
        if self._last_load_error:
            return {
                "valid": False,
                "reason": (
                    "Failed to load chain from disk: "
                    f"{self._last_load_error}"
                ),
            }

        if not self.chain:
            return {"valid": False, "reason": "Chain is empty"}

        prefix = "0" * self.difficulty

        for i in range(len(self.chain)):
            current = self.chain[i]

            # Hash integrity
            recomputed = current.compute_hash()
            if current.hash != recomputed:
                return {
                    "valid": False,
                    "reason": "Block hash mismatch (data tampered)",
                    "bad_block_index": i,
                }

            # PoW validity
            if not current.hash.startswith(prefix):
                return {
                    "valid": False,
                    "reason": "Proof-of-Work invalid for block",
                    "bad_block_index": i,
                }

            # Previous hash linkage
            if i == 0:
                if current.previous_hash != "0":
                    return {
                        "valid": False,
                        "reason": "Genesis previous_hash should be '0'",
                        "bad_block_index": i,
                    }
            else:
                previous = self.chain[i - 1]
                if current.previous_hash != previous.hash:
                    return {
                        "valid": False,
                        "reason": "previous_hash mismatch (chain broken)",
                        "bad_block_index": i,
                    }

        return {"valid": True}

    def to_dict(self) -> Dict[str, Any]:
        self._maybe_reload()
        return {
            "difficulty": self.difficulty,
            "length": len(self.chain),
            "chain": [b.to_dict() for b in self.chain],
            "verification": self.verify_chain(),
            "storage": {
                "path": self.storage_path,
                "last_load_error": self._last_load_error,
            },
        }

    def _save_chain(self) -> None:
        os.makedirs(os.path.dirname(self.storage_path) or ".", exist_ok=True)
        payload = {
            "difficulty": self.difficulty,
            "chain": [b.to_dict() for b in self.chain],
        }
        with open(self.storage_path, "w", encoding="utf-8") as f:
            f.write(_json_dumps_pretty(payload))
            f.write("\n")
        try:
            self._last_mtime = os.path.getmtime(self.storage_path)
        except OSError:
            self._last_mtime = None

    def _load_chain(self) -> bool:
        if not os.path.exists(self.storage_path):
            return False

        try:
            with open(self.storage_path, "r", encoding="utf-8") as f:
                payload = json.load(f)

            self.difficulty = max(
                1,
                int(payload.get("difficulty", self.difficulty)),
            )
            raw_chain = payload.get("chain", [])
            self.chain = [Block.from_dict(b) for b in raw_chain]
            self._last_load_error = None
            try:
                self._last_mtime = os.path.getmtime(self.storage_path)
            except OSError:
                self._last_mtime = None
            return len(self.chain) > 0
        except Exception as e:
            # Keep the current in-memory chain; just record the load failure.
            self._last_load_error = f"{type(e).__name__}: {e}"
            return False

    def _maybe_reload(self) -> None:
        """
        For demos: if you edit data/chain.json while the server is running,
        API calls will pick up the changes (so Verify fails immediately).
        """
        if not os.path.exists(self.storage_path):
            return

        try:
            mtime = os.path.getmtime(self.storage_path)
        except OSError:
            return

        if self._last_mtime is None or mtime != self._last_mtime:
            self._load_chain()

    def find_records(
        self,
        record_type: Optional[str] = None,
        plot_number: Optional[str] = None,
        owner_name: Optional[str] = None,
    ) -> List[Dict[str, Any]]:
        """
        Basic query helper for demos (traceability/audit search).
        """
        self._maybe_reload()
        results: List[Dict[str, Any]] = []
        for b in self.chain:
            r = b.record or {}
            if record_type and (
                str(r.get("record_type", "")).lower()
                != record_type.lower()
            ):
                continue
            if plot_number and (
                str(r.get("plot_number", "")).lower()
                != plot_number.lower()
            ):
                continue
            if owner_name and (
                str(r.get("owner_name", "")).lower()
                != owner_name.lower()
            ):
                continue
            results.append(
                {
                    "block_index": b.index,
                    "timestamp": b.timestamp,
                    "record": r,
                    "hash": b.hash,
                    "previous_hash": b.previous_hash,
                    "nonce": b.nonce,
                }
            )
        return results
