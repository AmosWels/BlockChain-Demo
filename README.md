## Simple Blockchain Application for E-Governance (Academic Mini-Prototype)

**Concept**: Blockchain-Based Public Records Register (land titles + other public records).  
This project demonstrates:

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
- **Persistence** to `data/chain.json` so you can tamper the file and re-verify

---

## Quick start (demo in 2–3 minutes)

### 1) Setup

From the project folder:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

### 2) Run the web demo

```bash
python app.py
```

Open the dashboard in your browser:

- `http://127.0.0.1:5000`

### 3) Add sample e-governance records

Use the form to add 2–3 records (each one mines a new block).

You can also use curl:

```bash
curl -s -X POST http://127.0.0.1:5000/api/records \
  -H "Content-Type: application/json" \
  -d '{"record_type":"land_title","owner_name":"Sarah","plot_number":"Plot 22, Mukono","transaction":"Transferred from John to Sarah"}' | python -m json.tool
```

### 4) Verify (valid chain)

Click **Verify** in the UI, or:

```bash
curl -s http://127.0.0.1:5000/api/verify | python -m json.tool
```

### 5) Tamper demo (prove immutability)

1. Stop the server (Ctrl+C).
2. Open `data/chain.json` and change any record text (e.g., transaction/owner).
3. Start the server again:

```bash
python app.py
```

4. Click **Verify** → it should report **INVALID** (hash mismatch or broken chain).

Tip: the server also detects changes to `data/chain.json` while running, so you can tamper and then click **Refresh chain** → **Verify** without restarting.

---

## CLI demo (optional)

```bash
python demo_cli.py
```

### If you see `ModuleNotFoundError: No module named 'flask'`

That means the `python` you used to run `app.py` is **not the same environment** where Flask was installed.

If you see output like `python: aliased to /usr/local/bin/python3.11`, your shell alias is forcing system Python and bypassing the venv.

Run these to confirm:

```bash
which python
python -c "import sys; print(sys.executable)"
python -m pip -V
python -c "import flask; print(flask.__version__)"
```

Then install Flask into the same interpreter:

```bash
python -m pip install -r requirements.txt
python app.py
```

If you want a guaranteed run command (bypasses activation issues):

```bash
./.venv/bin/python app.py
```

If `python` is aliased, fix it in zsh:

```bash
unalias python
hash -r
```

Or bypass aliases for a single command:

```bash
command python -m pip install -r requirements.txt
command python app.py
```

---

## Notes for your presentation (talking points)

- **Why e-governance**: land titles, licenses, civil registry, procurement — all benefit from tamper resistance and auditability.
- **What PoW adds**: makes rewriting history expensive (even in this simplified model).
- **What this prototype does not cover** (good to mention): distributed networking/consensus between multiple nodes, identity/permissions, encryption, and real governance workflows.
