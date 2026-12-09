
from datetime import datetime

from fastapi import FastAPI, Depends, HTTPException, status
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError

from database import Base, engine, get_db
from models import Book, Member, BorrowRecord
from schemas import (
    BookCreate, BookUpdate, BookOut,
    MemberCreate, MemberOut, BorrowRequest
)

Base.metadata.create_all(bind=engine)

app = FastAPI(title="Library Management API")


# 1. List all books
@app.get("/books", response_model=list[BookOut])
def get_books(db: Session = Depends(get_db)):
    return db.query(Book).all()


# 2. Get one book
@app.get("/books/{id}", response_model=BookOut)
def get_book(id: int, db: Session = Depends(get_db)):
    book = db.query(Book).filter(Book.id == id).first()
    if not book:
        raise HTTPException(404, "Book not found")
    return book


# 3. Add a book
@app.post("/books", response_model=BookOut,
          status_code=status.HTTP_201_CREATED)
def add_book(data: BookCreate, db: Session = Depends(get_db)):
    book = Book(
        title=data.title,
        author=data.author,
        total_copies=data.total_copies,
        available_copies=data.total_copies
    )
    db.add(book)
    db.commit()
    db.refresh(book)
    return book


# 4. Update a book
@app.put("/books/{id}", response_model=BookOut)
def update_book(id: int, data: BookUpdate,
                db: Session = Depends(get_db)):
    book = db.query(Book).filter(Book.id == id).first()
    if not book:
        raise HTTPException(404, "Book not found")

    borrowed = book.total_copies - book.available_copies
    if data.total_copies < borrowed:
        raise HTTPException(
            400, "Total copies cannot be less than borrowed copies"
        )

    book.title = data.title
    book.author = data.author
    book.total_copies = data.total_copies
    book.available_copies = data.total_copies - borrowed

    db.commit()
    db.refresh(book)
    return book


# 5. Delete a book
@app.delete("/books/{id}")
def delete_book(id: int, db: Session = Depends(get_db)):
    book = db.query(Book).filter(Book.id == id).first()
    if not book:
        raise HTTPException(404, "Book not found")

    if db.query(BorrowRecord).filter(
        BorrowRecord.book_id == id
    ).first():
        raise HTTPException(
            400, "Cannot delete a book with borrow history"
        )

    db.delete(book)
    db.commit()
    return {"message": "Book deleted successfully"}


# 6. List members
@app.get("/members", response_model=list[MemberOut])
def get_members(db: Session = Depends(get_db)):
    return db.query(Member).all()


# 7. Get one member
@app.get("/members/{id}", response_model=MemberOut)
def get_member(id: int, db: Session = Depends(get_db)):
    member = db.query(Member).filter(Member.id == id).first()
    if not member:
        raise HTTPException(404, "Member not found")
    return member


# 8. Register a member
@app.post("/members", response_model=MemberOut,
          status_code=status.HTTP_201_CREATED)
def add_member(data: MemberCreate, db: Session = Depends(get_db)):
    member = Member(name=data.name, email=str(data.email))
    db.add(member)

    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(400, "Email already registered")

    db.refresh(member)
    return member


# 9. Borrow a book
@app.post("/borrow", status_code=status.HTTP_201_CREATED)
def borrow_book(data: BorrowRequest, db: Session = Depends(get_db)):
    book = db.query(Book).filter(Book.id == data.book_id).first()
    member = db.query(Member).filter(
        Member.id == data.member_id
    ).first()

    if not book:
        raise HTTPException(404, "Book not found")
    if not member:
        raise HTTPException(404, "Member not found")
    if book.available_copies <= 0:
        raise HTTPException(400, "No copies available")

    book.available_copies -= 1
    record = BorrowRecord(
        book_id=book.id,
        member_id=member.id,
        status="borrowed"
    )

    db.add(record)
    db.commit()
    db.refresh(record)

    return {
        "message": "Book borrowed successfully",
        "borrow_record_id": record.id,
        "book_id": record.book_id,
        "member_id": record.member_id,
        "status": record.status,
        "available_copies": book.available_copies
    }


# 10. Return a book
@app.post("/return/{id}")
def return_book(id: int, db: Session = Depends(get_db)):
    record = db.query(BorrowRecord).filter(
        BorrowRecord.id == id
    ).first()

    if not record:
        raise HTTPException(404, "Borrow record not found")
    if record.status == "returned":
        raise HTTPException(400, "Book already returned")

    record.status = "returned"
    record.returned_at = datetime.utcnow()
    record.book.available_copies += 1

    db.commit()

    return {
        "message": "Book returned successfully",
        "borrow_record_id": record.id,
        "status": record.status,
        "available_copies": record.book.available_copies
    }


# 11. List all borrow records
@app.get("/borrow-records")
def get_borrow_records(db: Session = Depends(get_db)):
    records = db.query(BorrowRecord).all()

    return [
        {
            "id": r.id,
            "book_id": r.book_id,
            "book_title": r.book.title,
            "member_id": r.member_id,
            "member_name": r.member.name,
            "status": r.status,
            "borrowed_at": r.borrowed_at,
            "returned_at": r.returned_at
        }
        for r in records
    ]
