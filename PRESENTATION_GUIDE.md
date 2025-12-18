## Presentation notes

### Problem (e-governance)

- Public records can be altered and are hard to audit.
- This prototype shows a tamper-evident public register.

### Blockchain (definition)

- A blockchain is a list of blocks.
- Each block contains data + its hash + the previous block’s hash.

### What to point at in this app

- `record`: the public record (land title, license, etc.)
- `hash`: SHA-256 of the block contents
- `previous_hash`: links the chain
- `nonce`: used for Proof of Work (PoW)

### What to demonstrate

- Add records → new blocks are mined.
- Verify → recomputes hashes and checks links.
- Tamper `data/chain.json` → Refresh chain → Verify fails.
- Search by plot/owner → shows audit trail for land titles.

### Limits

- Single-node demo (not distributed).
- No signatures/identity/roles.
