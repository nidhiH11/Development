
# Attendance & Leave Management System

An HR management application built with FastAPI, PostgreSQL, SQLAlchemy, and Streamlit.

## Features

- Employee creation, directory, updates, and deactivation
- Employee check-in and check-out
- Attendance history and working-hour calculations
- Leave request submission and approval/rejection
- Leave balance tracking and overlap validation
- HR dashboard with attendance indicators
- Attendance and leave reports with CSV downloads
- API health checks and Swagger documentation

## Technology Stack

- Python
- FastAPI
- PostgreSQL
- SQLAlchemy ORM
- Pydantic
- Streamlit
- Pandas
- REST API

## Project Structure

    attendance_leave_management/
    ├── backend/
    │   ├── __init__.py
    │   ├── database.py
    │   ├── models.py
    │   ├── schemas.py
    │   └── main.py
    ├── frontend/
    │   └── app.py
    ├── .env.example
    ├── .gitignore
    ├── requirements.txt
    └── README.md

## Setup

1. Install Python and PostgreSQL.
2. Create a PostgreSQL database named `attendance_db`.
3. Create a virtual environment.
4. Install dependencies using `pip install -r requirements.txt`.
5. Create a `.env` file using `.env.example` as a template.
6. Update the database credentials in `.env`.

## Run the Backend

From the project root:

    uvicorn backend.main:app --reload

API documentation:

    http://127.0.0.1:8000/docs

## Run the Frontend

Open another terminal from the project root and activate the same virtual environment.

    streamlit run frontend/app.py

The Streamlit application normally opens at:

    http://localhost:8501

## Future Enhancements

- Authentication and role-based authorization
- Holiday and weekly-off calendar
- Automatic absent-record generation
- Configurable leave policies
- Automated tests and deployment
- Audit logs and notification support

## Project Purpose

This project demonstrates REST API development, relational database design,
data validation, business workflows, reporting, and frontend-backend integration.
