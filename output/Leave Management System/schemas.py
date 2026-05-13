from pydantic import BaseModel, EmailStr, Field, field_validator, ValidationInfo, ConfigDict
from datetime import datetime
from typing import Optional
from .models import LeaveStatus

class EmployeeBase(BaseModel):
    email: EmailStr
    full_name: str

class EmployeeCreate(EmployeeBase):
    password: str = Field(..., min_length=8)

class EmployeeResponse(EmployeeBase):
    id: int
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)

class LeaveRequestBase(BaseModel):
    start_date: datetime
    end_date: datetime
    reason: Optional[str] = None

class LeaveRequestCreate(LeaveRequestBase):
    @field_validator('end_date')
    @classmethod
    def end_date_must_be_after_start_date(cls, v: datetime, info: ValidationInfo) -> datetime:
        if 'start_date' in info.data and v < info.data['start_date']:
            raise ValueError('end_date must be after start_date')
        return v

class LeaveRequestUpdate(BaseModel):
    status: LeaveStatus

class LeaveRequestResponse(LeaveRequestBase):
    id: int
    employee_id: int
    status: LeaveStatus
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)

class Token(BaseModel):
    access_token: str
    token_type: str

class TokenData(BaseModel):
    user_id: Optional[str] = None