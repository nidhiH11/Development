
from datetime import date, datetime
from typing import Optional
from pydantic import BaseModel, ConfigDict, EmailStr, Field


class EmployeeCreate(BaseModel):
    employee_code: str = Field(min_length=2, max_length=20)
    full_name: str = Field(min_length=2, max_length=100)
    email: EmailStr
    department: str = Field(min_length=2, max_length=80)
    designation: str = Field(min_length=2, max_length=80)
    joining_date: date
    annual_leave_balance: int = Field(default=12, ge=0, le=60)


class EmployeeUpdate(BaseModel):
    full_name: Optional[str] = Field(default=None, min_length=2, max_length=100)
    department: Optional[str] = Field(default=None, min_length=2, max_length=80)
    designation: Optional[str] = Field(default=None, min_length=2, max_length=80)
    is_active: Optional[str] = None


class EmployeeOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    employee_code: str
    full_name: str
    email: EmailStr
    department: str
    designation: str
    joining_date: date
    annual_leave_balance: int
    is_active: str


class LeaveCreate(BaseModel):
    employee_id: int = Field(gt=0)
    leave_type: str
    start_date: date
    end_date: date
    reason: str = Field(min_length=5, max_length=500)


class LeaveReview(BaseModel):
    decision: str
    reviewer_comment: Optional[str] = Field(default=None, max_length=500)


class LeaveOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    employee_id: int
    leave_type: str
    start_date: date
    end_date: date
    reason: str
    status: str
    reviewer_comment: Optional[str]
    reviewed_at: Optional[datetime]
    created_at: datetime
