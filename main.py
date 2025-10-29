from fastapi import FastAPI, HTTPException, Depends, status
from typing import Optional

from validation import *
from annotations import LibraryManager
from errors import BookNotAvailable


app = FastAPI()


def get_library_manager():
    return LibraryManager()


# Эндпоинты для книг
@app.post("/books/", response_model=BookResponse, status_code=status.HTTP_201_CREATED)
def create_book(
        isbn: str,
        book_data: BookCreate,
        manager: LibraryManager = Depends(get_library_manager)
):
    try:
        book = manager.add_book(
            isbn=isbn,
            title=book_data.title,
            author=book_data.author,
            year=book_data.year,
            categories=book_data.categories,
            available=book_data.available
        )
        return BookResponse(isbn=isbn, **book.model_dump())
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail="Внутренняя ошибка сервера")


@app.get("/books/{isbn}", response_model=BookResponse)
def get_book(isbn: str, manager: LibraryManager = Depends(get_library_manager)):
    book = manager.find_book(isbn)
    if not book:
        raise HTTPException(status_code=404, detail="Книга не найдена")
    return BookResponse(isbn=isbn, **book.model_dump())


@app.get("/books/", response_model=Dict[str, BookResponse])
def get_all_books(manager: LibraryManager = Depends(get_library_manager)):
    books = manager.get_all_books()
    return {
        isbn: BookResponse(isbn=isbn, **book.model_dump())
        for isbn, book in books.items()
    }


@app.post("/books/{isbn}/borrow", response_model=MessageResponse)
def borrow_book(
        isbn: str,
        borrow_request: BorrowRequest,
        manager: LibraryManager = Depends(get_library_manager)
):
    try:
        manager.borrow_book(isbn, borrow_request.user_membership_id)
        return MessageResponse(message="Книга успешно взята")
    except BookNotAvailable as e:
        raise HTTPException(status_code=400, detail=str(e))
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail="Внутренняя ошибка сервера")


@app.post("/books/{isbn}/return", response_model=MessageResponse)
def return_book(isbn: str, manager: LibraryManager = Depends(get_library_manager)):
    try:
        manager.return_book(isbn)
        return MessageResponse(message="Книга успешно возвращена")
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail="Внутренняя ошибка сервера")


# Эндпоинты для пользователей
@app.post("/users/", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
def create_user(
        user_data: UserCreate,
        manager: LibraryManager = Depends(get_library_manager)
):
    try:
        user = manager.add_user(
            name=user_data.name,
            email=user_data.email,
            membership_id=user_data.membership_id
        )
        return UserResponse(**user.model_dump())
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail="Внутренняя ошибка сервера")


@app.get("/users/", response_model=Dict[str, UserResponse])
def get_all_users(manager: LibraryManager = Depends(get_library_manager)):

    users = manager.get_all_users()
    return {
        membership_id: UserResponse(**user.model_dump())
        for membership_id, user in users.items()
    }


@app.get("/users/{membership_id}", response_model=UserResponse)
def get_user(membership_id: str, manager: LibraryManager = Depends(get_library_manager)):

    users = manager.get_all_users()
    if membership_id not in users:
        raise HTTPException(status_code=404, detail="Пользователь не найден")
    return UserResponse(**users[membership_id].model_dump())


@app.get("/stats/", response_model=LibraryStats)
def get_library_stats(manager: LibraryManager = Depends(get_library_manager)):
    stats = manager.get_library_stats()
    return LibraryStats(**stats)


@app.get("/search/books/", response_model=Dict[str, BookResponse])
def search_books(
        title: Optional[str] = None,
        author: Optional[str] = None,
        manager: LibraryManager = Depends(get_library_manager)
):

    all_books = manager.get_all_books()
    result = {}

    for isbn, book in all_books.items():
        if title and title.lower() not in book.title.lower():
            continue
        if author and author.lower() not in book.author.lower():
            continue
        result[isbn] = BookResponse(isbn=isbn, **book.model_dump())

    return result



@app.get("/")
def read_root():
    return {"message": "Добро пожаловать в систему управления библиотекой!"}



if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="0.0.0.0", port=8000)