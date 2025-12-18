import os
from typing import Any, Dict

from flask import Flask, jsonify, render_template, request

from blockchain import EGovBlockchain


def create_app() -> Flask:
    app = Flask(__name__)

    difficulty = int(os.environ.get("DIFFICULTY", "2"))
    storage_path = os.environ.get("CHAIN_PATH", "data/chain.json")
    bc = EGovBlockchain(difficulty=difficulty, storage_path=storage_path)

    @app.get("/")
    def index():
        return render_template(
            "index.html",
            difficulty=bc.difficulty,
            chain_path=bc.storage_path,
        )

    @app.get("/api/chain")
    def api_chain():
        return jsonify(bc.to_dict())

    @app.get("/api/verify")
    def api_verify():
        return jsonify(bc.verify_chain())

    @app.get("/api/records/search")
    def api_search():
        record_type = request.args.get("record_type")
        plot_number = request.args.get("plot_number")
        owner_name = request.args.get("owner_name")
        results = bc.find_records(
            record_type=record_type,
            plot_number=plot_number,
            owner_name=owner_name,
        )
        return jsonify({"count": len(results), "results": results})

    @app.post("/api/records")
    def api_add_record():
        body: Dict[str, Any] = request.get_json(force=True, silent=False) or {}

        # Refuse to write to an invalid/tampered chain
        # (good governance behavior).
        check = bc.verify_chain()
        if not check.get("valid", False):
            return jsonify(
                {
                    "error": (
                        "Blockchain is invalid (tampered or broken). "
                        "Refusing to add new records."
                    ),
                    "verification": check,
                    "fix": (
                        "Restore/repair data/chain.json "
                        "(or delete it to reset), then try again."
                    ),
                }
            ), 409

        record_type = str(body.get("record_type", "")).strip() or "land_title"
        record: Dict[str, Any] = {"record_type": record_type}

        # Land title (mini-prototype) — the “main” academic demo
        if record_type == "land_title":
            required = ["owner_name", "plot_number", "transaction"]
            missing = [k for k in required if not str(body.get(k, "")).strip()]
            if missing:
                return jsonify(
                    {
                        "error": "Missing required fields for land_title",
                        "missing": missing,
                        "example": {
                            "record_type": "land_title",
                            "owner_name": "Sarah",
                            "plot_number": "Plot 22, Mukono",
                            "transaction": "Transferred from John to Sarah",
                        },
                    }
                ), 400

            record.update(
                {
                    "owner_name": str(body["owner_name"]).strip(),
                    "plot_number": str(body["plot_number"]).strip(),
                    "transaction": str(body["transaction"]).strip(),
                }
            )
        else:
            # Generic e-gov record (license, birth, procurement,
            # service_request, etc.)
            # Students can extend the schema easily.
            if not str(body.get("details", "")).strip():
                return jsonify(
                    {
                        "error": "Missing 'details' for non-land_title record",
                        "example": {
                            "record_type": "birth_registration",
                            "details": (
                                "Birth Certificate #8790 registered "
                                "for Baby Amina."
                            ),
                        },
                    }
                ), 400

            record["details"] = str(body["details"]).strip()

        block = bc.add_record(record)
        return jsonify(
            {
                "message": "Record added",
                "block": block.to_dict(),
                "verification": bc.verify_chain(),
            }
        )

    return app


if __name__ == "__main__":
    app = create_app()
    app.run(
        host="127.0.0.1",
        port=int(os.environ.get("PORT", "5000")),
        debug=True,
    )
