# Singing Bowl Export Desk — Backend API

FastAPI + SQLite backend for the **Singing Bowl Export Desk** B2B lead-generation and
email-outreach application.

```
React Frontend
      ↓
FastAPI Backend
      ↓
SERPAPI          →  Business Leads
      ↓
SQLite Database
      ↓
Email Campaign
      ↓
Gmail API
      ↓
Business Customer
```

---

## 1. Project overview

The backend provides REST APIs for:

- Searching Google for business leads via **SERPAPI** (keywords, countries, seed URLs).
- Extracting business details (name, email, phone, website, country), scoring,
  deduplicating, and storing leads in **SQLite**.
- Building email campaigns with a personalized HTML template.
- Sending individual or bulk emails through the **Gmail API** with OAuth 2.0,
  including PDF catalog attachments.
- Uploading/managing PDF catalogs, exporting leads to CSV, viewing statistics,
  checking integration status, and resetting the database.

All integration credentials live only in the backend — never in the React frontend.

## 2. Features

| Area          | Endpoints                                                            |
| ------------- | -------------------------------------------------------------------- |
| Health        | `GET /api/health`                                                    |
| Stats         | `GET /api/stats`                                                     |
| Settings      | `GET /api/settings/status`                                           |
| Leads         | `POST /api/leads/search`, `GET /api/leads`, `GET /api/leads/export`, `GET/DELETE /api/leads/{id}`, `POST /api/leads/{id}/send-email` |
| Campaigns     | `POST /api/campaign`, `GET /api/campaign/latest`, `POST /api/campaign/send` |
| Catalogs      | `POST /api/catalog/upload`, `GET /api/catalog/latest`, `DELETE /api/catalog/{id}` |
| Database      | `POST /api/database/reset` (confirmation protected)                 |

## 3. Technology stack

- Python 3.11+
- FastAPI + Uvicorn
- SQLAlchemy 2.x + SQLite
- Pydantic v2
- httpx (SERPAPI client)
- pandas (CSV export)
- google-api-python-client + google-auth-oauthlib (Gmail API, OAuth 2.0)
- python-dotenv (environment configuration)
- python-multipart (PDF uploads)

## 4. Folder structure

```
backend/
├── app/
│   ├── __init__.py
│   ├── main.py              # FastAPI app: CORS, routers, error handling, lifespan
│   ├── config.py            # Environment configuration (loads .env)
│   ├── database.py          # SQLAlchemy engine / session / init
│   ├── errors.py            # APIError / ConfigurationError
│   ├── models.py            # Lead, Campaign, EmailLog, Catalog
│   ├── schemas.py           # Pydantic request/response models
│   ├── routers/
│   │   ├── leads.py
│   │   ├── campaign.py
│   │   ├── catalog.py
│   │   ├── stats.py
│   │   ├── settings.py
│   │   └── database_admin.py
│   ├── services/
│   │   ├── serpapi_service.py   # SERPAPI client + error mapping
│   │   ├── lead_service.py      # extraction, scoring, dedup, persistence
│   │   ├── email_service.py     # send orchestration + EmailLog
│   │   ├── gmail_service.py     # OAuth 2.0 + Gmail API send
│   │   ├── template_service.py  # {{variable}} personalization
│   │   └── csv_service.py       # pandas CSV export
│   └── utils/
│       ├── validators.py        # email/phone validation & extraction
│       └── helpers.py           # timestamps, safe filenames, country codes
├── uploads/               # uploaded PDF catalogs (gitignored contents)
├── credentials/           # Gmail OAuth files (gitignored contents)
├── tests/                 # pytest API tests
├── .env.example
├── .env                   # your local config (never commit)
├── requirements.txt
├── run.py
└── README.md
```

## 5. Installation

Requires Python 3.11+.

```bash
cd backend

# Create and activate a virtual environment
python -m venv venv

# Windows
venv\Scripts\activate
# macOS / Linux
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

## 6. Environment variables

Copy the template and fill in real values:

```bash
cp .env.example .env
```

| Variable            | Purpose                                             | Example                          |
| ------------------- | --------------------------------------------------- | -------------------------------- |
| `SERPAPI_KEY`       | SERPAPI API key (get it at serpapi.com)             | `SERPAPI_KEY=abc123...`          |
| `GMAIL_SENDER_EMAIL`| Gmail account that sends emails                     | `GMAIL_SENDER_EMAIL=you@gmail.com` |
| `WHATSAPP_NUMBER`   | Injected into `{{whatsappNumber}}` in templates     | `+91 XXXXX XXXXX`                |
| `UNSUBSCRIBE_URL`   | Injected into `{{unsubscribeUrl}}` in templates     | `https://singingbowlexport.com/unsubscribe` |
| `FRONTEND_URL`      | Comma-separated allowed CORS origins                | `http://localhost:5173,http://localhost:3000` |
| `DATABASE_URL`      | SQLAlchemy database URL                             | `sqlite:///./singing_bowl.db`    |
| `PORT`              | Port used by `python run.py`                        | `8000`                           |

`.env` and all credential files are gitignored — never commit them.

## 7. SERPAPI setup

1. Create a free account at <https://serpapi.com> and copy your API key.
2. Put it in `backend/.env`:

   ```
   SERPAPI_KEY=your_serpapi_key_here
   ```

3. Restart the backend. `GET /api/settings/status` will then report the
   Search API as connected.

> The key is used only by the backend. If it is missing or invalid, the
> search endpoint returns a clear error — it never fakes a successful search.

## 8. Gmail OAuth setup

The backend uses **OAuth 2.0** with the Gmail API. No Gmail password is ever
stored.

1. Go to the <a href="https://console.cloud.google.com" target="_blank">Google Cloud Console</a>
   and create a project (or reuse one).
2. Enable the **Gmail API** for the project.
3. Create **OAuth client ID** credentials of type **Desktop app**.
4. Download the client secrets as JSON and save them as:

   ```
   backend/credentials/credentials.json
   ```

5. Set the sender in `backend/.env`:

   ```
   GMAIL_SENDER_EMAIL=your_email@gmail.com
   ```

6. Start the backend and trigger any send (single or bulk). The first send
   opens a local browser window to complete the consent flow; the authorized
   token is stored at:

   ```
   backend/credentials/token.json
   ```

7. On a headless server, run the flow once on a machine with a browser,
   then copy `credentials.json` and `token.json` to the server.

> **Scope:** only `https://www.googleapis.com/auth/gmail.send` (send-only).
> If the token expires, delete `token.json` and repeat the flow.

## 9. Database setup

SQLite requires no separate server. On startup the backend creates the
database file (`singing_bowl.db`) and all tables automatically:

- `leads` — business leads
- `campaigns` — email campaigns
- `email_logs` — every send attempt (sent/failed)
- `catalogs` — uploaded PDF records

Startup never deletes existing data. To clear data, call
`POST /api/database/reset` with `{"confirm": true}` (confirmation is
required to prevent accidental resets).

## 10. Running the backend

```bash
cd backend
venv\Scripts\activate            # Windows
uvicorn app.main:app --reload --port 8000
```

Or simply:

```bash
python run.py
```

The API is then available at:

- API root: <http://localhost:8000>
- Swagger UI: <http://localhost:8000/docs>
- ReDoc: <http://localhost:8000/redoc>

## 11. API documentation

Interactive Swagger documentation is generated automatically at
**http://localhost:8000/docs** — every endpoint includes its summary,
description, request/response models, and error responses.

Error responses always use this shape:

```json
{
  "success": false,
  "message": "Human-readable message",
  "error": "Technical detail (no secrets, no stack traces)"
}
```

Common status codes: `400` bad request · `404` not found · `422` validation
error · `429` rate limit · `502` external API error · `503` service not
configured · `500` internal error.

## 12. Connecting the React frontend

The React frontend calls these endpoints (CORS is preconfigured for
`http://localhost:5173` and `http://localhost:3000`; add your own URL via
`FRONTEND_URL` in `.env`):

| Method | Endpoint                     | Frontend action        |
| ------ | ---------------------------- | ---------------------- |
| GET    | `/api/health`                | API health             |
| GET    | `/api/stats`                 | Dashboard stat cards   |
| GET    | `/api/settings/status`       | Connections section    |
| POST   | `/api/leads/search`          | Search Leads form      |
| GET    | `/api/leads`                 | Leads table            |
| GET    | `/api/leads/{lead_id}`       | Lead details           |
| DELETE | `/api/leads/{lead_id}`       | Delete lead            |
| POST   | `/api/leads/{lead_id}/send-email` | Send email to lead |
| POST   | `/api/campaign`              | Save campaign          |
| GET    | `/api/campaign/latest`       | Load campaign          |
| POST   | `/api/campaign/send`         | Bulk email             |
| POST   | `/api/catalog/upload`        | Upload PDF catalog     |
| GET    | `/api/catalog/latest`        | Latest catalog         |
| DELETE | `/api/catalog/{catalog_id}`  | Delete catalog         |
| GET    | `/api/leads/export`          | Export CSV             |
| POST   | `/api/database/reset`        | Reset database         |

Example search request:

```json
{
  "keywords": "singing bowls wholesale",
  "countries": ["USA", "UK"],
  "limit": 5,
  "seed_urls": ["https://example.com/contact"]
}
```

## 13. Email template variables

Supported variables (replaced per-lead before sending):

- `{{ownerName}}` — lead owner name; if unavailable the greeting becomes
  `Hello,` instead of `Hello None,`
- `{{businessName}}` — lead business name
- `{{whatsappNumber}}` — from `WHATSAPP_NUMBER` in `.env`
- `{{unsubscribeUrl}}` — from `UNSUBSCRIBE_URL` in `.env`

## 14. Email sending safety

- Emails are sent **only** when the user explicitly calls the send endpoints
  — nothing is sent at startup or on a timer.
- Leads without a valid email are never sent to (they are skipped in bulk
  sends with a clear reason).
- Already-emailed leads are not re-sent automatically.
- Every attempt is written to `email_logs` (sent/failed + error message).
- A single failure in a bulk campaign does **not** stop the remaining leads.
- Configuration problems (missing Gmail credentials) return a clear error
  and are **not** recorded as lead failures.

## 15. Security notes

- API keys and OAuth secrets live in `backend/.env` and
  `backend/credentials/` — both gitignored.
- No secret is ever returned by an API response.
- CORS allows only explicit frontend origins (never `*`).
- Uploaded files get random safe names; client paths are never trusted.
- Error responses never include stack traces.

## 16. Troubleshooting

| Problem                                   | Fix                                                        |
| ----------------------------------------- | ---------------------------------------------------------- |
| `ImportError` on startup                  | Activate the venv and `pip install -r requirements.txt`    |
| Search returns 503 "SERPAPI is not configured" | Set `SERPAPI_KEY` in `backend/.env` and restart       |
| Search returns "Invalid SERPAPI key"      | Check the key at serpapi.com and refresh `.env`            |
| Send returns 503 "Gmail is not configured"| Add `credentials/credentials.json` + set `GMAIL_SENDER_EMAIL` |
| "Gmail authorization expired"             | Delete `credentials/token.json` and re-run the OAuth flow  |
| Upload rejected                           | File must be `.pdf` with `%PDF` header, max 20 MB          |
| CORS error in the browser                 | Add the frontend URL to `FRONTEND_URL` in `.env`           |
| Port 8000 already in use                  | `uvicorn app.main:app --reload --port 8001`                |

## 17. Running the tests

```bash
cd backend
venv\Scripts\activate
python -m pytest tests -v
```

Tests run against an isolated test database with credentials unset, so they
verify configuration errors are returned clearly (never fake success).
