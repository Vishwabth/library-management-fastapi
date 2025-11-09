from datetime import datetime, date
from pydantic import BaseModel, EmailStr, Field, validator
from typing import Optional, List, Literal
import re
class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"

class UserBase(BaseModel):
    email: EmailStr
    full_name: str
    is_active: bool = True
    role: Literal["user", "admin"] = "user"

class UserCreate(UserBase):
    password: str

    @validator("password")
    def validate_password_strength(cls, value):
        # Must contain: uppercase, lowercase, digit, special char, min length 8
        pattern = r'^(?=.*[a-z])(?=.*[A-Z])(?=.*\d)(?=.*[\W_]).{8,}$'
        if not re.match(pattern, value):
            raise ValueError(
                "Password must be at least 8 characters long and include: "
                "1 uppercase, 1 lowercase, 1 digit, and 1 special character (e.g., @, #, $, !)"
            )
        return value
    role: str = "user"

class UserOut(UserBase):
    id: int
    is_active: bool
    class Config:
      from_attributes = True

class AuthorBase(BaseModel):
    name: str
    bio: Optional[str] = None
class AuthorCreate(AuthorBase):
    pass        
class BookInline(BaseModel):
    id: int
    title: str
    available: bool
    class Config:
      from_attributes = True
class AuthorOut(AuthorBase):
    id: int
    books: List[BookInline] = []
    class Config:
     from_attributes = True


class BookBase(BaseModel):
    title: str
    publication_date: Optional[date] = None
    available: bool = True
    author_id: int
class BookCreate(BookBase):
    pass
class BookUpdate(BaseModel):
    title: Optional[str] = None
    publication_date: Optional[date] = None
    author_id: Optional[int] = None
    available: Optional[bool] = None
class BookOut(BookBase):
    id: int 
    available: bool
    author: AuthorBase
    class Config:
          from_attributes = True

class BorrowCreate(BaseModel):
    book_id: int


class BorrowOut(BaseModel):
    id: int
    book: BookInline
    borrowed_at: datetime
    due_at: datetime
    returned_at: Optional[datetime] = None
    class Config:
      from_attributes = True