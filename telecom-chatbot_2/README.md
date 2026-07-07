# Telecom Chatbot

A production-ready telecom customer support chatbot built with **FastAPI**, **LangGraph**, and **SQLite**.

The chatbot helps users perform self-service actions such as:
1. Checking account balances, data allowances, and talktime minutes.
2. Querying unpaid bills.
3. Making bill payments securely using mock payment methods.

---

## Project Structure

```
telecom-chatbot/
│
├─ chatbot/
│  ├─ app/
│  │  ├─ main.py                    # FastAPI entrypoint
│  │  ├─ api/
│  │  │  └─ chat_routes.py          # FastAPI routes
│  │  │
│  │  ├─ graph/
│  │  │  ├─ state.py                # LangGraph state schema
│  │  │  ├─ builder.py              # LangGraph compilation & edges
│  │  │  ├─ nodes/                  # LangGraph workflow nodes
│  │  │  │  ├─ load_user_context.py
│  │  │  │  ├─ detect_intent.py
│  │  │  │  ├─ handle_balance.py
│  │  │  │  ├─ prepare_payment.py
│  │  │  │  ├─ collect_missing_payment_info.py
│  │  │  │  ├─ execute_payment.py
│  │  │  │  └─ format_response.py
│  │  │  └─ prompts/
│  │  │     └─ intent_prompt.py
│  │  │
│  │  ├─ db/
│  │  │  ├─ database.py             # SQLite helper and connection factory
│  │  │  ├─ schema.sql              # Database schema definition
│  │  │  ├─ seed.py                 # SQLite database seeding script
│  │  │  └─ repositories/            # Repository pattern classes
│  │  │     ├─ user_repo.py
│  │  │     ├─ balance_repo.py
│  │  │     ├─ bill_repo.py
│  │  │     ├─ payment_repo.py
│  │  │     └─ session_repo.py
│  │  │
│  │  ├─ tools/                     # Domain-specific helpers
│  │  │  ├─ balance_tools.py
│  │  │  ├─ billing_tools.py
│  │  │  ├─ payment_tools.py
│  │  │  └─ session_tools.py
│  │  │
│  │  ├─ services/
│  │  │  └─ llm_service.py          # Google Gemini service using LangChain
│  │  │
│  │  ├─ models/
│  │  │  ├─ request_models.py       # Pydantic request body models
│  │  │  └─ response_models.py      # Pydantic response models
│  │  │
│  │  └─ config/
│  │     └─ settings.py             # Environment configuration settings
│  │
│  ├─ requirements.txt
│  └─ README.md
│
├─ tests/                           # Integration and unit tests
│  ├─ test_balance_flow.py
│  ├─ test_payment_flow.py
│  └─ test_session_flow.py
│
└─ telecom.db                       # SQLite Database file
```

---

## Installation & Setup

### 1. Prerequisites
Ensure you have Python 3.10+ installed.

### 2. Install Dependencies
Using `uv`:
```bash
uv pip install -r requirements.txt
```
Or using standard `pip`:
```bash
pip install -r requirements.txt
```

### 3. Environment Variables
Make sure you have your Google API Key set up in a `.env` file at the root:
```env
GOOGLE_API_KEY=your-api-key-here
LLM_MODEL=gemini-2.5-flash
```

---

## Database Seeding
To initialize the SQLite database schema and seed it with sample data:
```bash
uv run python chatbot/app/db/seed.py
```

### Seeded Test Accounts
1. **John Doe**
   - Phone: `+1234567890`
   - Balance: `$45.50` | Data: `12.5 GB` | Talktime: `350 minutes`
   - Unpaid Bill: `Bill ID: 1` | Amount: `$50.00`
2. **Jane Smith**
   - Phone: `+1987654321`
   - Balance: `$10.00` | Data: `0.5 GB` | Talktime: `10 minutes`
   - Unpaid Bill: `Bill ID: 3` | Amount: `$85.00`

---

## Running the Application

To run the FastAPI server locally:
```bash
uv run uvicorn chatbot.app.main:app --reload
```
The API documentation will be available at [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs).

---

## Running Tests

To run all automated flows and integration tests:
```bash
uv run pytest
```
