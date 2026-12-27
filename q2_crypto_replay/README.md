# Q2 — Cryptographic Replay Testing, Stateful Nonces & Hash-Chain API Chaining

## Overview
Local FastAPI mock payment gateway implementing:
1. `POST /api/v1/transactions` — generates dynamic `X-Transaction-Id`, cryptographic `X-Challenge-Nonce` (`secrets.token_urlsafe(32)`), localized microsecond `X-Server-Timestamp`, `X-Salt-Sequence`, and initial SHA-256 `X-Chain-Hash`.
2. Dynamic **HMAC-SHA512** authentication header (`X-Frugal-Mac`).
3. `PUT /api/v1/transactions/{tx_id}` — verifies HMAC-SHA512 in constant time, validates timestamp drift, consumes stateful nonce, rejects duplicates within the replay window using **HTTP 409 Conflict**, and advances the SHA-256 transaction hash chain.
4. High-risk vulnerability alerting (`security/alerts.py`) emitting `CRITICAL HIGH_RISK_DATA_MUTATION_VULNERABILITY` if a duplicate replay is erroneously accepted (`200`/`201`).

## Canonical Request Signing Specification
```text
{HTTP_METHOD}\n
{REQUEST_PATH}\n
{TRANSACTION_ID}\n
{CHALLENGE_NONCE}\n
{LOCALIZED_MICROSECOND_TIMESTAMP}\n
{SALT_SEQUENCE}\n
{SHA256_HEX(RAW_REQUEST_BODY)}
```
Keyed with `f"{HMAC_SECRET}:{SALT_SEQUENCE}".encode("utf-8")` using `HMAC-SHA512`, serialized as lowercase hex in `X-Frugal-Mac`.

## Sample Request / Response Flow
1. **POST `/api/v1/transactions`**
   - Body: `{"account_id":"ACC-FRUGAL-001","amount_cents":100000,"currency":"INR"}`
   - Response `201 Created` Headers: `X-Transaction-Id`, `X-Challenge-Nonce`, `X-Server-Timestamp`, `X-Salt-Sequence`, `X-Chain-Hash`
2. **PUT `/api/v1/transactions/{tx_id}`**
   - Headers: `X-Frugal-Mac`, `X-Challenge-Nonce`, `X-Server-Timestamp`, `X-Salt-Sequence`
   - Response `200 OK` (first valid request)
3. **Replay identical PUT within 150 ms**
   - Response `409 Conflict`: `{"detail":{"code":"REPLAY_DETECTED_MAC","message":"..."}}`

## Run Gateway Manually
```powershell
python -m q2_crypto_replay.app.main
```
Swagger UI: `http://127.0.0.1:8012/docs`

## Run Automated Tests
```powershell
pytest q2_crypto_replay/tests -m q2 --html=q2_crypto_replay/reports/q2_report.html --self-contained-html --junitxml=q2_crypto_replay/reports/q2_junit.xml
```

