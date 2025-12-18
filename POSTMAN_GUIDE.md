## Postman Demo Guide (E-Governance Mini Blockchain)

### 0) Start the server
Run one of these:

```bash
cd /Users/amoswelike/projects/blockchain
./.venv/bin/python app.py
```

Or:

```bash
cd /Users/amoswelike/projects/blockchain
./run_demo.sh
```

Server base URL:
- `http://127.0.0.1:5000`

---

## Recommended Postman setup

### 1) Create a Postman Environment (optional but clean)
- **Environment name**: `E-Gov Blockchain (Local)`
- **Variable**: `baseUrl`
- **Initial value**: `http://127.0.0.1:5000`
- **Current value**: `http://127.0.0.1:5000`

Then use `{{baseUrl}}` in request URLs.

---

## Requests to create in a Collection

### 1) View blockchain (Transparency)
- **Method**: `GET`
- **URL**: `{{baseUrl}}/api/chain`
- **Headers**: none

What to point out:
- `length`
- `chain[]` blocks include `hash`, `previous_hash`, `nonce`, `record`
- `verification.valid` should be `true`

---

### 2) Verify chain (Integrity / Immutability check)
- **Method**: `GET`
- **URL**: `{{baseUrl}}/api/verify`

Expected response:
- `{ "valid": true }` (until you tamper)

---

### 3) Add land title record (Traceability / Audit trail)
- **Method**: `POST`
- **URL**: `{{baseUrl}}/api/records`
- **Headers**:
  - `Content-Type: application/json`
- **Body** → `raw` → `JSON`:

```json
{
  "record_type": "land_title",
  "owner_name": "John",
  "plot_number": "Plot 22, Mukono",
  "transaction": "Issued to John (initial registration)"
}
```

Send again with an ownership transfer:

```json
{
  "record_type": "land_title",
  "owner_name": "Sarah",
  "plot_number": "Plot 22, Mukono",
  "transaction": "Transferred from John to Sarah"
}
```

What to point out:
- Response contains the mined `block`
- `block.hash` starts with `00` (PoW difficulty=2)
- `block.previous_hash` links to the previous block

---

### 4) Add another e-governance record (Breadth)
- **Method**: `POST`
- **URL**: `{{baseUrl}}/api/records`
- **Headers**:
  - `Content-Type: application/json`
- **Body** → `raw` → `JSON`:

```json
{
  "record_type": "business_license",
  "details": "Business License #1023 issued to Kato Bakery."
}
```

You can also try:

```json
{
  "record_type": "birth_registration",
  "details": "Birth Certificate #8790 registered for Baby Amina."
}
```

---

### 5) Search records (Traceability)
- **Method**: `GET`
- **URL**:
  - By plot: `{{baseUrl}}/api/records/search?record_type=land_title&plot_number=Plot%2022,%20Mukono`
  - By owner: `{{baseUrl}}/api/records/search?record_type=land_title&owner_name=Sarah`

Expected response:
- `count`
- `results[]` includes `block_index` and the stored `record`

---

## “Tamper Proof” demo (Immutability)

### 1) Create a valid chain first
Use the `POST /api/records` requests a few times, then confirm:
- `GET /api/verify` returns `valid: true`

### 2) Tamper the stored chain file
1. Stop the server (Ctrl+C).
2. Edit: `data/chain.json`
3. Change any old record text (e.g., owner name “Sarah” → “Eve”).
4. Start the server again.

### 3) Verify after tampering
Run in Postman:
- `GET {{baseUrl}}/api/verify`

Expected result:
- `valid: false`
- A `reason` like “Block hash mismatch (data tampered)”


