# Release Request Management System (RMS)

A centralised backend platform for managing the complete lifecycle of **RRS Requests** — from submission through multi-level approvals to production deployment — built for the Banking domain.

---

## Tech Stack

| Layer | Technology |
|---|---|
| Language | Python 3.11+ |
| Framework | FastAPI |
| Database | MySQL 8.x |
| ORM | SQLAlchemy 2.x |
| Migrations | Alembic |
| Auth | JWT (python-jose) + bcrypt |
| Validation | Pydantic v2 |
| Testing | pytest |

---

## Project Structure

```
rms/
├── main.py                          # FastAPI app entry point
├── requirements.txt
├── .env                             # Environment variables (never commit)
├── .env.example                     # Template
├── alembic.ini                      # Alembic config
├── alembic/
│   ├── env.py
│   └── versions/
│       └── 001_initial_schema.py    # Full MySQL schema
└── app/
    ├── api/v1/
    │   ├── router.py
    │   └── endpoints/
    │       ├── auth.py              # POST /login, /register, /refresh, GET /me
    │       ├── users.py             # User management
    │       ├── release_requests.py  # Core RRS CRUD + state transitions
    │       ├── approvals.py         # Approval submission + history
    │       └── audit.py             # Full audit trail
    ├── core/
    │   ├── config.py                # Settings from .env
    │   ├── security.py              # JWT encode/decode, password hashing
    │   └── dependencies.py          # RBAC FastAPI dependencies
    ├── db/
    │   ├── base.py                  # DeclarativeBase + TimestampMixin
    │   └── session.py               # MySQL engine + get_db()
    ├── models/                      # SQLAlchemy ORM models
    ├── schemas/                     # Pydantic request/response schemas
    ├── services/
    │   ├── state_machine.py         # ★ Core state machine logic
    │   ├── release_service.py       # Release CRUD + transitions
    │   ├── approval_service.py      # Approval chain logic
    │   └── auth_service.py          # Register / Login / Refresh
    └── utils/
        ├── enums.py                 # All Enums (Status, Role, Priority…)
        └── helpers.py               # RRS number generator
```

---

## State Machine — Release Lifecycle

```
DRAFT
  └─(Developer)──► SUBMITTED
                      └─(Tech Lead)──► TECH_LEAD_REVIEW
                                          ├─ APPROVE ──► TECH_LEAD_APPROVED
                                          │                  └─(Rel.Mgr)──► RELEASE_MANAGER_REVIEW
                                          │                                      ├─ APPROVE ──► RELEASE_MANAGER_APPROVED
                                          │                                      │                  └──► SCHEDULED ──► DEPLOYING ──► DEPLOYED
                                          │                                      └─ REJECT  ──► RELEASE_MANAGER_REJECTED ──► TECH_LEAD_REVIEW
                                          └─ REJECT  ──► TECH_LEAD_REJECTED ──► DRAFT (rework)

Any non-terminal state ──(Release Manager / Admin)──► CANCELLED
```

---

## Roles & Permissions

| Role | Capabilities |
|---|---|
| `developer` | Create, submit, update DRAFT/REJECTED requests |
| `tech_lead` | Tech Lead review: approve or reject, assign to RM Review |
| `release_manager` | RM review, schedule, deploy, cancel any request |
| `admin` | Full access to all transitions and operations |

---

## Quick Start

### 1. Clone & Install
```bash
git clone <repo>
cd rms
python -m venv venv
source venv/bin/activate      # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

### 2. Create MySQL Database
```sql
CREATE DATABASE rms_db CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
CREATE USER 'rms_user'@'localhost' IDENTIFIED BY 'your_password';
GRANT ALL PRIVILEGES ON rms_db.* TO 'rms_user'@'localhost';
FLUSH PRIVILEGES;
```

### 3. Configure Environment
```bash
cp .env.example .env
# Edit .env with your DB credentials and SECRET_KEY
```

### 4. Run Migrations
```bash
alembic upgrade head
```

### 5. Start Server
```bash
uvicorn main:app --reload --port 8000
```

### 6. API Docs
Open: http://localhost:8000/docs

---

## Key API Endpoints

| Method | Endpoint | Auth | Description |
|---|---|---|---|
| POST | `/api/v1/auth/register` | ✗ | Register new user |
| POST | `/api/v1/auth/login` | ✗ | Get JWT tokens |
| POST | `/api/v1/auth/refresh` | ✗ | Refresh access token |
| GET | `/api/v1/auth/me` | ✓ | Current user profile |
| POST | `/api/v1/release-requests/` | ✓ | Create RRS |
| GET | `/api/v1/release-requests/` | ✓ | List all RRS |
| GET | `/api/v1/release-requests/{id}` | ✓ | Get RRS + allowed transitions |
| PATCH | `/api/v1/release-requests/{id}` | ✓ | Update DRAFT/REJECTED RRS |
| POST | `/api/v1/release-requests/{id}/transition` | ✓ | Trigger state transition |
| POST | `/api/v1/release-requests/{id}/approvals` | Tech Lead+ | Submit approval decision |
| GET | `/api/v1/release-requests/{id}/approvals` | Tech Lead+ | Approval history |
| GET | `/api/v1/audit/release-requests/{id}` | ✓ | Full audit trail for RRS |
| GET | `/api/v1/audit/` | ✓ | Platform-wide audit logs |

---

## Running Tests

```bash
pytest tests/ -v
```

---

## Environment Variables

| Variable | Description |
|---|---|
| `SECRET_KEY` | JWT signing key (min 32 chars) |
| `ALGORITHM` | JWT algorithm (default: HS256) |
| `ACCESS_TOKEN_EXPIRE_MINUTES` | Token expiry (default: 30) |
| `DB_HOST` | MySQL host |
| `DB_PORT` | MySQL port (default: 3306) |
| `DB_NAME` | Database name |
| `DB_USER` | Database user |
| `DB_PASSWORD` | Database password |
