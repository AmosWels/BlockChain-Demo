## Postman Demo Guide

### Start the server

```bash
./.venv/bin/python app.py
```

Base URL:
- `http://127.0.0.1:5000`

---

## Postman environment (optional)

Create an environment variable:
- `baseUrl` = `http://127.0.0.1:5000`

---

## Requests

### View chain
- `GET {{baseUrl}}/api/chain`

---

### Verify chain
- `GET {{baseUrl}}/api/verify`

---

### Add land title record
- `POST {{baseUrl}}/api/records`
- Header: `Content-Type: application/json`
- Body (raw JSON):

```json
{
  "record_type": "land_title",
  "owner_name": "John",
  "plot_number": "Plot 22, Mukono",
  "transaction": "Issued to John (initial registration)"
}
```

Send again (transfer):

```json
{
  "record_type": "land_title",
  "owner_name": "Sarah",
  "plot_number": "Plot 22, Mukono",
  "transaction": "Transferred from John to Sarah"
}
```

---

### Add another record type
- `POST {{baseUrl}}/api/records`
- Header: `Content-Type: application/json`
- Body (raw JSON):

```json
{
  "record_type": "business_license",
  "details": "Business License #1023 issued to Kato Bakery."
}
```

---

### Search (audit trail)
- By plot:
  - `GET {{baseUrl}}/api/records/search?record_type=land_title&plot_number=Plot%2022,%20Mukono`
- By owner:
  - `GET {{baseUrl}}/api/records/search?record_type=land_title&owner_name=Sarah`

---

## Tamper demo

1. Add 2–3 records.
2. Edit `data/chain.json` (change any old `record` text or `hash`).
3. `GET {{baseUrl}}/api/verify` should return `valid: false`.


