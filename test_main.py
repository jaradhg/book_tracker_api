import pytest
from fastapi.testclient import TestClient
from main import app, books_db, ReadingStatus, Book, BookUpdate

client = TestClient(app)

@pytest.fixture(autouse=True)
def clear_db():
    books_db.clear()


# --- add_book() ---

def test_add_book():
    # Arrange
    book = Book(id=1, title="1984", author="George Orwell")
    assert len(books_db) == 0

    # Act
    response = client.post("/books", json=book.model_dump())

    # Assert
    assert response.status_code == 201
    assert len(books_db) == 1

def test_add_book_with_invalid_data_returns_400():
    book = Book(id=1, title="1984", author="George Orwell", status=ReadingStatus.READING, rating=5)

    response = client.post("/books", json=book.model_dump())

    assert response.status_code == 400
    assert len(books_db) == 0


# --- get_books() ---

def test_get_books_returns_all():
    book1 = Book(id=1, title="1984", author="George Orwell")
    book2 = Book(id=2, title="Dune", author="Frank Herbert")
    books_db.extend([book1, book2])

    response = client.get("/books")

    assert response.status_code == 200
    assert response.json() == [book1.model_dump(), book2.model_dump()]

def test_get_books_returns_filtered():
    book1 = Book(id=1, title="1984", author="George Orwell", status=ReadingStatus.FINISHED)
    book2 = Book(id=2, title="Dune", author="Frank Herbert", status=ReadingStatus.WANT_TO_READ)
    books_db.extend([book1, book2])
    params = {"status": ReadingStatus.FINISHED.value}

    response = client.get("/books", params=params)

    assert response.status_code == 200
    assert response.json() == [book1.model_dump()]


# --- get_book() ---

def test_get_book():
    book1 = Book(id=1, title="1984", author="George Orwell", status=ReadingStatus.FINISHED)
    book2 = Book(id=2, title="Dune", author="Frank Herbert", status=ReadingStatus.WANT_TO_READ)
    books_db.extend([book1, book2])
    book_id = book2.id

    response = client.get(f"/books/{book_id}")

    assert response.status_code == 200
    assert response.json() == book2.model_dump()
    
def test_get_book_non_existent_returns_404():
    book1 = Book(id=1, title="1984", author="George Orwell", status=ReadingStatus.FINISHED)
    book2 = Book(id=2, title="Dune", author="Frank Herbert", status=ReadingStatus.WANT_TO_READ)
    books_db.extend([book1, book2])
    book_id = 999

    response = client.get(f"/books/{book_id}")

    assert response.status_code == 404


# --- update_book() ---

def test_update_book_changes_status():
    book = Book(id=1, title="Dune", author="Frank Herbert", status=ReadingStatus.WANT_TO_READ)
    books_db.append(book)
    book_update = BookUpdate(status=ReadingStatus.READING)
    book_expected = Book(id=1, title="Dune", author="Frank Herbert", status=ReadingStatus.READING)

    response = client.patch(f"/books/{book.id}", json=book_update.model_dump())

    assert response.status_code == 200
    assert response.json() == book_expected.model_dump()
    
def test_update_book_add_rating_to_unfinished_book_returns_400():
    book = Book(id=1, title="Dune", author="Frank Herbert", status=ReadingStatus.WANT_TO_READ)
    books_db.append(book)
    book_update = BookUpdate(rating=5)

    response = client.patch(f"/books/{book.id}", json=book_update.model_dump())

    assert response.status_code == 400
    
def test_update_book_change_status_of_rated_book_returns_400():
    book = Book(id=1, title="Dune", author="Frank Herbert", status=ReadingStatus.FINISHED, rating=5)
    books_db.append(book)
    book_update = BookUpdate(status=ReadingStatus.WANT_TO_READ)

    response = client.patch(f"/books/{book.id}", json=book_update.model_dump())

    assert response.status_code == 400


# --- delete_book() ---

def test_delete_book():
    book1 = Book(id=1, title="1984", author="George Orwell", status=ReadingStatus.FINISHED)
    book2 = Book(id=2, title="Dune", author="Frank Herbert", status=ReadingStatus.WANT_TO_READ)
    books_db.extend([book1, book2])
    book_id = book1.id

    response = client.delete(f"/books/{book_id}")

    assert response.status_code == 204
    assert len(books_db) == 1
    assert books_db[0].id == book2.id

def test_delete_book_non_existent_returns_404():
    book1 = Book(id=1, title="1984", author="George Orwell", status=ReadingStatus.FINISHED)
    book2 = Book(id=2, title="Dune", author="Frank Herbert", status=ReadingStatus.WANT_TO_READ)
    books_db.extend([book1, book2])
    book_id = 999

    response = client.delete(f"/books/{book_id}")

    assert response.status_code == 404
