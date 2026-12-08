from enum import Enum
from typing import Optional
from fastapi import FastAPI, HTTPException, Query
from pydantic import BaseModel, Field

app = FastAPI(title="Book Tracker API")

class ReadingStatus(str, Enum):
    WANT_TO_READ = "want_to_read"
    READING = "reading"
    FINISHED = "finished"

# --- Data models ---
class BookCreate(BaseModel):
    title: str
    author: str
    status: ReadingStatus = ReadingStatus.WANT_TO_READ
    rating: Optional[int] = Field(None, ge=1, le=5)
    notes: Optional[str] = None

class BookUpdate(BaseModel):
    status: Optional[ReadingStatus] = None
    rating: Optional[int] = Field(None, ge=1, le=5)
    notes: Optional[str] = None

class Book(BookCreate):
    id: int

# In-memory database.
# TODO: persist with sqlite.
books_db: list[Book] = []
next_id = 1

# --- Endpoints ---

# Create: Add a new book.
@app.post("/books", response_model=Book, status_code=201)
def add_book(book_data: BookCreate):
    global next_id

    # Business rule: Only allow ratings for finished books.
    if book_data.rating is not None and book_data.status != ReadingStatus.FINISHED:
        raise HTTPException(
            status_code=400,
            detail="You can't rate a book you haven't finished reading!"
        )

    new_book = Book(id=next_id, **book_data.model_dump())
    books_db.append(new_book)
    next_id += 1
    return new_book

# Read all: Get all books, with an optional filter on status.
@app.get("/books", response_model=list[Book])
def get_books(status: Optional[ReadingStatus] = Query(None, description="Filter by reading status")):
    if status is not None:
        return [book for book in books_db if book.status == status]
    return books_db

# Read one: Get a book by its ID
@app.get("/books/{book_id}", response_model=Book)
def get_book(book_id: int):
    for book in books_db:
        if book.id == book_id:
            return book
    raise HTTPException(status_code=404, detail="Book not found")

# Update: Change status, rating, or notes
@app.patch("/books/{book_id}", response_model=Book)
def update_book(book_id: int, updates: BookUpdate):
    for book in books_db:
        if book.id == book_id:
            # Enforce our business rule here, too -- don't let an unfinished book have a rating.
            status = updates.status if updates.status is not None else book.status
            rating = updates.rating if updates.rating is not None else book.rating
            if rating is not None and status != ReadingStatus.FINISHED:
                raise HTTPException(
                    status_code=400,
                    detail="A book that isn't finished can't have a rating."
                )
            # Apply updates.
            if updates.status is not None:
                book.status = updates.status
            if updates.rating is not None:
                book.rating = updates.rating
            if updates.notes is not None:
                book.notes = updates.notes
            return book
    raise HTTPException(status_code=404, detail="Book not found")

# Delete: Remove a book
@app.delete("/books/{book_id}", status_code=204)
def delete_book(book_id: int):
    for index, book in enumerate(books_db):
        if book.id == book_id:
            books_db.pop(index)
            return
    raise HTTPException(status_code=404, detail="Book not found")
