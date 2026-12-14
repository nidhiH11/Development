# Library Management API

## Project Overview
A Library Management API built using Python, FastAPI, SQLAlchemy, and PostgreSQL.

It manages books, library members, borrowing transactions, and returns.

## Features
- Add, view, update, and delete books
- Register and view members
- Borrow and return books
- Track available copies automatically
- View borrowing history and status
- Validate input and handle errors

## Technologies
- Python
- FastAPI
- PostgreSQL
- SQLAlchemy
- Pydantic

## Installation

1. Clone the repository.
2. Create and activate a virtual environment.
3. Install dependencies using `pip install -r requirements.txt`.
4. Create a PostgreSQL database named `library_db`.
5. Configure the database connection in `database.py`.
6. Start the application using `uvicorn main:app --reload`.

## API Documentation

Open `http://127.0.0.1:8000/docs` after starting the server.

## Learning Outcomes
Learned REST APIs, database relationships, input validation, CRUD operations, and error handling.