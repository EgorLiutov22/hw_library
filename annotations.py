from typing import Optional, Any

from validation import *
from logs import log_operation, logger
from errors import BookNotAvailable


class LibraryManager:
    def __init__(self):
        self.library = Library()

    @log_operation
    def add_book(self, isbn: str, title: str, author: str, year: int,
                 categories: List[str], available: bool = True) -> Book:

        if isbn in self.library.books:
            raise ValueError(f"Книга с ISBN {isbn} уже существует")

        book = Book(
            title=title,
            author=author,
            year=year,
            available=available,
            categories=categories
        )

        self.library.books[isbn] = book
        logger.info(f"Книга '{title}' добавлена в библиотеку")
        return book

    @log_operation
    def find_book(self, isbn: str) -> Optional[Book]:

        return self.library.books.get(isbn)

    @log_operation
    def find_books_by_title(self, title: str) -> List[Book]:

        return [book for book in self.library.books.values()
                if title.lower() in book.title.lower()]

    @log_operation
    def borrow_book(self, isbn: str, user_membership_id: str) -> bool:

        book = self.find_book(isbn)

        if not book:
            raise ValueError(f"Книга с ISBN {isbn} не найдена")

        if not book.available:
            raise BookNotAvailable(f"Книга '{book.title}' недоступна для взятия")

        if user_membership_id not in self.library.users:
            raise ValueError(f"Пользователь с ID {user_membership_id} не найден")

        book.available = False
        logger.info(f"Книга '{book.title}' взята пользователем {user_membership_id}")
        return True

    @log_operation
    def return_book(self, isbn: str) -> bool:

        book = self.find_book(isbn)

        if not book:
            raise ValueError(f"Книга с ISBN {isbn} не найдена")

        if book.available:
            raise ValueError(f"Книга '{book.title}' уже доступна в библиотеке")

        book.available = True
        logger.info(f"Книга '{book.title}' возвращена в библиотеку")
        return True

    @log_operation
    def add_user(self, name: str, email: str, membership_id: str) -> User:

        if membership_id in self.library.users:
            raise ValueError(f"Пользователь с ID {membership_id} уже существует")

        user = User(name=name, email=email, membership_id=membership_id)
        self.library.users[membership_id] = user
        logger.info(f"Пользователь '{name}' добавлен в библиотеку")
        return user

    def get_library_stats(self) -> Dict[str, Any]:

        return {
            "total_books": self.library.total_books(),
            "available_books": self.library.available_books(),
            "borrowed_books": self.library.total_books() - self.library.available_books(),
            "total_users": len(self.library.users)
        }