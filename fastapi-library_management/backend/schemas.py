
from pydantic import BaseModel, ConfigDict, Field, EmailStr


class BookCreate(BaseModel):
    title: str = Field(min_length=1, max_length=150)
    author: str = Field(min_length=1, max_length=100)
    total_copies: int = Field(ge=1)


class BookUpdate(BookCreate):
    pass


class BookOut(BaseModel):
    id: int
    title: str
    author: str
    total_copies: int
    available_copies: int

    model_config = ConfigDict(from_attributes=True)


class MemberCreate(BaseModel):
    name: str = Field(min_length=1, max_length=100)
    email: EmailStr


class MemberOut(BaseModel):
    id: int
    name: str
    email: EmailStr

    model_config = ConfigDict(from_attributes=True)


class BorrowRequest(BaseModel):
    book_id: int = Field(gt=0)
    member_id: int = Field(gt=0)
