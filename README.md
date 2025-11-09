# Library Management API (FastAPI)

Backend service that manages **Users, Authors, Books**, and the **Borrow/Return** workflow with **JWT auth** and **role-based access (user/admin)**.

## Tech
- FastAPI, Uvicorn
- SQLAlchemy 2.x, SQLite
- Pydantic v2
- JWT (python-jose), passlib[bcrypt]

## Quickstart

```bash
python -m venv .venv
# Windows
. .venv\Scripts\activate
# macOS/Linux
source .venv/bin/activate

pip install -r requirements.txt

set SECRET_KEY="dev-secret"
set DATABASE_URL="sqlite:///./library.db"

uvicorn app.main:app --reload

Open Swagger: http://127.0.0.1:8000/docs

```
## API Overview
Auth

- POST /api/v1/auth/register – register user (role: user or admin)

- POST /api/v1/auth/login – login, receive JWT

After login, click Authorize in Swagger and paste:
``` bash
Bearer <access_token>
```
**Authors (protected)**

- POST /api/v1/authors – admin only

- GET /api/v1/authors – list (pagination)

- GET /api/v1/authors/{author_id} – details (includes books)

**Books (protected)**

- POST /api/v1/books – admin only

- GET /api/v1/books – list (search/filter/pagination)

- GET /api/v1/books/{book_id} – details

- PATCH /api/v1/books/{book_id} – admin only

- DELETE /api/v1/books/{book_id} – admin only (blocked if borrowed)

**Borrowing (protected)**

- POST /api/v1/borrow – borrow (user/admin)

- POST /api/v1/borrow/return/{record_id} – return (same borrower)

- GET /api/v1/borrow/history – my history (user/admin)

## Example cURL

**Register (admin)**
``` bash
curl -X POST http://127.0.0.1:8000/api/v1/auth/register \
  -H "Content-Type: application/json" \
  -d '{
    "email":"admin@example.com",
    "full_name":"Library Admin",
    "password":"Admin@123",
    "role":"admin"
  }'
```
**Login**
```bash
curl -X POST http://127.0.0.1:8000/api/v1/auth/login \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "username=admin@example.com&password=Admin@123"
```
Copy access_token from the response. For subsequent calls:
```bash
-H "Authorization: Bearer <token>"
```
**Create Author (admin)**
```bash
curl -X POST http://127.0.0.1:8000/api/v1/authors \
  -H "Authorization: Bearer <token>" \
  -H "Content-Type: application/json" \
  -d '{"name":"J.K. Rowling","bio":"British author"}'
```
**Create Book (admin)**
```bash
curl -X POST http://127.0.0.1:8000/api/v1/books \
  -H "Authorization: Bearer <token>" \
  -H "Content-Type: application/json" \
  -d '{"title":"Harry Potter and the Philosopher'\''s Stone","publication_date":"1997-06-26","author_id":1}'
```
**List Books (user/admin)**
```bash
curl -X GET "http://127.0.0.1:8000/api/v1/books?author_id=1&available=true" \
  -H "Authorization: Bearer <token>"
```
**Borrow (user/admin)**
```bash
curl -X POST http://127.0.0.1:8000/api/v1/borrow \
  -H "Authorization: Bearer <token>" \
  -H "Content-Type: application/json" \
  -d '{"book_id":1}'
```
**Return (same user)**
```bash
curl -X POST http://127.0.0.1:8000/api/v1/borrow \
  -H "Authorization: Bearer <token>" \
  -H "Content-Type: application/json" \
  -d '{"book_id":1}'
```
**History (user/admin)**
```bash
curl -X GET http://127.0.0.1:8000/api/v1/borrow/history \
  -H "Authorization: Bearer <token>"
```

## Structure
```bash
app/
  __init__.py
  main.py
  database.py
  models.py
  schemas.py
  utils/
    __init__.py
    security.py
  deps.py
  auth.py
  routers/
    __init__.py
    authors.py
    books.py
    borrow.py
```
## Notes
- Default DB is SQLite. To use Postgres, set DATABASE_URL accordingly and install psycopg2-binary.
- If you change models (e.g., add columns), delete library.db or add Alembic migrations.

