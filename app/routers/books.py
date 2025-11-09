from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List, Optional

from .. import schemas, models
from ..database import get_db
from ..deps import get_current_user, require_admin

router = APIRouter(prefix="/api/v1/books", tags=["Books"])

@router.get("", response_model=List[schemas.BookOut])
def list_books(
    db: Session = Depends(get_db),
    user = Depends(get_current_user),
    skip: int = Query(0, ge=0),
    limit: int = Query(10, ge=1, le=100),
    q: Optional[str] = Query(None),
    author_id: Optional[int] = Query(None),
    available: Optional[bool] = Query(None),
):
    query = db.query(models.Book)

    if q:
        query = query.filter(models.Book.title.ilike(f"%{q}%"))
    if author_id:
        query = query.filter(models.Book.author_id == author_id)
    if available is not None:
        query = query.filter(models.Book.available == available)

    return query.offset(skip).limit(limit).all()

@router.get("/{book_id}", response_model=schemas.BookOut)
def get_book(book_id: int, db: Session = Depends(get_db), user = Depends(get_current_user)):
    book = db.get(models.Book, book_id)
    if not book:
        raise HTTPException(status_code=404, detail="Book not found")
    return book

@router.post("", response_model=schemas.BookOut, status_code=201)
def create_book(book_in: schemas.BookCreate, db: Session = Depends(get_db), user = Depends(require_admin)):
    author = db.get(models.Author, book_in.author_id)
    if not author:
        raise HTTPException(status_code=400, detail="Author does not exist")

    existing = db.query(models.Book).filter(
        models.Book.title == book_in.title,
        models.Book.author_id == book_in.author_id
    ).first()
    if existing:
        raise HTTPException(status_code=400, detail="Book already exists for this author")

    book = models.Book(**book_in.model_dump())
    db.add(book)
    db.commit()
    db.refresh(book)
    return book

@router.patch("/{book_id}", response_model=schemas.BookOut)
def update_book(book_id: int, book_in: schemas.BookUpdate, db: Session = Depends(get_db), user = Depends(require_admin)):
    book = db.get(models.Book, book_id)
    if not book:
        raise HTTPException(status_code=404, detail="Book not found")

    data = book_in.model_dump(exclude_unset=True)
    for key, value in data.items():
        setattr(book, key, value)

    db.commit()
    db.refresh(book)
    return book


@router.delete("/{book_id}", status_code=204)
def delete_book(book_id: int, db: Session = Depends(get_db), user = Depends(require_admin)):
    book = db.get(models.Book, book_id)
    if not book:
        return

    active_borrow = (
        db.query(models.BorrowRecord)
        .filter(models.BorrowRecord.book_id == book_id, models.BorrowRecord.returned_at.is_(None))
        .first()
    )
    if active_borrow:
        raise HTTPException(status_code=400, detail="Cannot delete a book that is currently borrowed")

    db.delete(book)
    db.commit()
