## Guided Classroom Demo (5–8 minutes)

### Goal
Demonstrate how blockchain concepts apply to e-governance records:
- **Integrity** (hash links)
- **Immutability** (tamper detection)
- **Transparency** (viewable chain)
- **Traceability** (audit trail / search)

---

## Demo A — Web Dashboard (recommended)

### 1) Start the app

```bash
cd /Users/amoswelike/projects/blockchain
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python app.py
```

Open:
- `http://127.0.0.1:5000`

### 2) Add land title records (traceability)
Add these two records (same plot, two ownership events):

1) Land title:
- Owner: John
- Plot: Plot 22, Mukono
- Transaction: Issued to John (initial registration)

2) Land title:
- Owner: Sarah
- Plot: Plot 22, Mukono
- Transaction: Transferred from John to Sarah

Point out:
- Each click **mines a new block**
- Hashes start with zeros (PoW)
- Each block stores `previous_hash` (chain linking)

### 3) Add a non-land e-gov record (breadth)
Change record type to `business_license` and set:
- Details: Business License #1023 issued to Kato Bakery.

### 4) Verify chain (should pass)
Click **Verify**.

Explain:
- The app recomputes each block hash and checks link consistency.

### 5) Tamper demo (immutability)
1. Stop the server (`Ctrl+C`).
2. Edit the file `data/chain.json` and change ANY record text (e.g. change “Sarah” to “Eve”).
3. Start server again:

```bash
python app.py
```

4. Click **Verify** → it should fail with a reason like:
- “Block hash mismatch (data tampered)”

Your key line:
> “If you change a past record, the block hash changes and the chain breaks — that’s the tamper evidence.”

---

## Demo B — API (if you want to show endpoints)

### 1) Add a land record

```bash
curl -s -X POST http://127.0.0.1:5000/api/records \
  -H "Content-Type: application/json" \
  -d '{"record_type":"land_title","owner_name":"Sarah","plot_number":"Plot 22, Mukono","transaction":"Transferred from John to Sarah"}' | python -m json.tool
```

### 2) View the chain

```bash
curl -s http://127.0.0.1:5000/api/chain | python -m json.tool
```

### 3) Search (audit trail)

```bash
curl -s "http://127.0.0.1:5000/api/records/search?record_type=land_title&plot_number=Plot%2022,%20Mukono" | python -m json.tool
```

---

## Optional “extra marks” knobs
- Increase PoW difficulty (slower mining, stronger “rewriting history is expensive” message):

```bash
DIFFICULTY=3 python app.py
```


