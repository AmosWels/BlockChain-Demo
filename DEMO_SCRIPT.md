## Demo script (classroom)

---

## Web demo

### 1) Start the app

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
./.venv/bin/python app.py
```

Open:
- `http://127.0.0.1:5000`

### 2) Add land title records (same plot)

1) Land title:
- Owner: John
- Plot: Plot 22, Mukono
- Transaction: Issued to John (initial registration)

2) Land title:
- Owner: Sarah
- Plot: Plot 22, Mukono
- Transaction: Transferred from John to Sarah

Point out: `hash`, `previous_hash`, `nonce`.

### 3) Add a non-land e-gov record (breadth)
Change record type to `business_license` and set:
- Details: Business License #1023 issued to Kato Bakery.

### 4) Verify
Click **Verify** (valid should be true).

### 5) Tamper demo
1. Edit `data/chain.json` and change any old `record` text or any `hash`.
2. In the UI: **Refresh chain** → **Verify** (should be invalid).

---

## API demo (optional)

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

## Optional
Increase PoW difficulty:

```bash
DIFFICULTY=3 ./.venv/bin/python app.py
```


