from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from typing import List


from .. import schemas, models
from ..deps import get_current_user, require_admin
from ..database import get_db


router = APIRouter(prefix="/api/v1/authors", tags=["authors"])


@router.post("", response_model=schemas.AuthorOut, status_code=201)
def create_author(author_in: schemas.AuthorCreate, db: Session = Depends(get_db), user=Depends(require_admin)):
    exists = db.query(models.Author).filter(models.Author.name == author_in.name).first()
    if exists:
     raise HTTPException(status_code=400, detail="Author already exists")
    author = models.Author(**author_in.model_dump())
    db.add(author)
    db.commit()
    db.refresh(author)
    return author


@router.get("", response_model=List[schemas.AuthorOut])
def list_authors(
    db: Session = Depends(get_db),
    user=Depends(get_current_user),
    skip: int = Query(0, ge=0),
    limit: int = Query(10, ge=1, le=100),
    ):
    authors = db.query(models.Author).offset(skip).limit(limit).all()
    return authors


@router.get("/{author_id}", response_model=schemas.AuthorOut)
def get_author(author_id: int, db: Session = Depends(get_db), user=Depends(get_current_user)):
    author = db.get(models.Author, author_id)
    if not author:
     raise HTTPException(status_code=404, detail="Author not found")
    return author