from datetime import datetime
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List

from .. import schemas, models
from ..database import get_db
from ..deps import get_current_user

router = APIRouter(prefix="/api/v1/borrow", tags=["Borrow / Return"])


@router.post("", response_model=schemas.BorrowOut, status_code=201)
def borrow_book(
    payload: schemas.BorrowCreate,
    db: Session = Depends(get_db),
    user = Depends(get_current_user)
):
    book = db.get(models.Book, payload.book_id)
    if not book:
        raise HTTPException(status_code=404, detail="Book not found")

    if not book.available:
        raise HTTPException(status_code=400, detail="Book is not available")

    record = models.BorrowRecord(
        user_id=user.id,
        book_id=book.id,
        due_at=models.BorrowRecord.default_due(days=14)
    )

    book.available = False
    db.add(record)
    db.add(book)
    db.commit()
    db.refresh(record)

    return record


@router.post("/return/{record_id}", response_model=schemas.BorrowOut)
def return_book(
    record_id: int,
    db: Session = Depends(get_db),
    user = Depends(get_current_user)
):
    record = db.get(models.BorrowRecord, record_id)
    if not record:
        raise HTTPException(status_code=404, detail="Borrow record not found")

    if record.user_id != user.id:
        raise HTTPException(status_code=403, detail="Not authorized to return this book")

    if record.returned_at:
        return record  # Already returned

    record.returned_at = datetime.utcnow()

    book = db.get(models.Book, record.book_id)
    if book:
        book.available = True
        db.add(book)

    db.add(record)
    db.commit()
    db.refresh(record)

    return record

@router.get("/history", response_model=List[schemas.BorrowOut])
def borrow_history(
    db: Session = Depends(get_db),
    user = Depends(get_current_user)
):
    return (
        db.query(models.BorrowRecord)
        .filter(models.BorrowRecord.user_id == user.id)
        .order_by(models.BorrowRecord.borrowed_at.desc())
        .all()
    )
