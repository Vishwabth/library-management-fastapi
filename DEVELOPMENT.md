## What I Built
A FastAPI backend for a Library system with:
- JWT authentication
- Role-based access (`user`, `admin`)
- Entities: `User`, `Author`, `Book`, `BorrowRecord`
- Borrow/Return lifecycle and availability enforcement
- Search/filters + pagination for books

## Key Decisions
- **RBAC**: Only admins can mutate catalog (authors/books). Users can view and borrow/return.
- **SQLite by default** for easy review; can switch to Postgres by changing `DATABASE_URL`.
- **SQLAlchemy 2.x** typing (`Mapped`, `mapped_column`) for clarity and future-proofing.

## Challenges & Fixes
1. **SQLAlchemy `DeclarativeBase` / `mapped_column` import errors**
   - Root cause: environment had SQLAlchemy 1.x.
   - Fix: pin to `SQLAlchemy==2.0.29` (requirements), or fallback to `declarative_base()` & `Column` if needed.

2. **Python `str | None` typing error**
   - Root cause: running on Python < 3.10.
   - Fix: replaced with `Optional[str]` and imported from `typing`.

3. **401/403 confusion in Swagger**
   - 401 from expired/missing token.
   - 403 when logged-in `user` tries admin-only actions.
   - Resolution: added `require_admin` dependency and clear Swagger testing steps.

4. **Prevent deleting borrowed books**
   - Before deletion, check `BorrowRecord` where `returned_at is NULL`.

5. **Returning only by the borrower**
   - Compare `record.user_id` with current user id; forbid if different.

## What I’d Do With More Time
- Add **Alembic** migrations.
- Add **Pytest + httpx** E2E tests for auth, authors, books, borrow flow.
- Add rate limiting & request logging (structlog).
- Add overdue detection, reminders, and fines.
- Add `/users/me` endpoint and refresh tokens.

## What I Learned
- Careful version pinning avoids environment traps.
- RBAC + JWT is clean with FastAPI dependencies.
- Swagger flows are great for showcasing secure endpoints.