from pydantic import BaseModel, EmailStr, Field
from typing import Dict, List


class Book(BaseModel):
    title: str
    author: str
    year: int
    available: bool

    @classmethod
    def validate_categories(cls, v: List[str]) -> List[str]:

        if not v:
            raise ValueError("Книга должна иметь хотя бы одну категорию")
        if len(v) > 5:
            raise ValueError("Книга не может иметь более 5 категорий")
        return [category.strip().title() for category in v if category.strip()]


class User(BaseModel):
    name: str
    email: EmailStr
    membership_id: str


class Library(BaseModel):
    books: Dict[str, Book] = Field(default_factory=dict)
    users: Dict[str, User] = Field(default_factory=dict)

    def total_books(self) -> int:
        return len(self.books)

    def available_books(self) -> int:
        return sum(1 for book in self.books.values() if book.available)


class BookCreate(BaseModel):
    title: str = Field(..., min_length=1, max_length=200)
    author: str = Field(..., min_length=1, max_length=100)
    year: int = Field(..., ge=1000, le=datetime.now().year)
    categories: List[str] = Field(..., min_items=1, max_items=5)
    available: bool = True


class BookResponse(BaseModel):
    isbn: str
    title: str
    author: str
    year: int
    available: bool
    categories: List[str]


class UserCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=100)
    email: EmailStr
    membership_id: str = Field(..., min_length=1)


class UserResponse(BaseModel):
    name: str
    email: str
    membership_id: str


class BorrowRequest(BaseModel):
    user_membership_id: str


class MessageResponse(BaseModel):
    message: str


class LibraryStats(BaseModel):
    total_books: int
    available_books: int
    borrowed_books: int
    total_users: int
