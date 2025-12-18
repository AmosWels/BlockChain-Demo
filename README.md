## Simple Blockchain Application for E-Governance (Academic Mini-Prototype)

**Concept**: Blockchain-Based Public Records Register (land titles + other records).

This prototype demonstrates:

- **Immutability**: tampering changes hashes and breaks validation
- **Integrity**: each block links to the previous via `previous_hash`
- **Transparency**: anyone can view the chain
- **Traceability**: records can be searched (basic audit trail)

### What’s included

- **Proof of Work (PoW)** mining (leading-zero difficulty)
- **Flask API**
  - `GET /api/chain` view the blockchain
  - `POST /api/records` add a record (mines a new block)
  - `GET /api/verify` verify chain validity
  - `GET /api/records/search?...` search records (traceability)
- **Web dashboard** at `/` to add/view records
- **Persistence** to `data/chain.json` for tamper demo

---

## Quick start

### Setup + run

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python app.py
```

### Or run with the script

```bash
chmod +x run_demo.sh
./run_demo.sh
```

Open the dashboard in your browser:

- `http://127.0.0.1:5000`

### Add a sample record (optional)

Example with curl:

```bash
curl -s -X POST http://127.0.0.1:5000/api/records \
  -H "Content-Type: application/json" \
  -d '{"record_type":"land_title","owner_name":"Sarah","plot_number":"Plot 22, Mukono","transaction":"Transferred from John to Sarah"}' | python -m json.tool
```

### Verify

Click **Verify** in the UI, or:

```bash
curl -s http://127.0.0.1:5000/api/verify | python -m json.tool
```

### Tamper demo (immutability)

1. Add 2–3 records.
2. Open `data/chain.json` and change any old `record` text (or any `hash`).
3. In the UI: **Refresh chain** → **Verify** (should be invalid).

---

## CLI demo

```bash
python demo_cli.py
```

### If you see `ModuleNotFoundError: No module named 'flask'`

Run the venv python directly:

```bash
./.venv/bin/python -m pip install -r requirements.txt
./.venv/bin/python app.py
```
