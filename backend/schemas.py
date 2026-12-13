from pydantic import BaseModel, EmailStr, ConfigDict, Field
from datetime import date, time, datetime
from pydantic import BaseModel, EmailStr
from decimal import Decimal
from typing import Optional
from pydantic import BaseModel, EmailStr
from typing import Optional

# ==================================
# 1. USER SCHEMAS
# ==================================

class UserCreate(BaseModel):

    username: str

    email: EmailStr

    password: str

    role: str


class UserResponse(BaseModel):

    id: int
    username: str
    email: EmailStr
    role: str
    is_active: bool
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


# ==================================
# 2. EMPLOYEE SCHEMAS
# ==================================

class EmployeeCreate(BaseModel):
    employee_name: str
    email: EmailStr
    password: str
    phone: str
    department: str
    designation: str
    skills: str
    is_available: bool = True


class EmployeeResponse(BaseModel):

    id: int

    user_id: int

    employee_name: str

    phone: Optional[str]

    department: Optional[str]

    designation: Optional[str]

    skills: Optional[str]

    is_available: bool

    model_config = ConfigDict(from_attributes=True)


# ==================================
# SHIFT SCHEMAS
# ==================================

class ShiftCreate(BaseModel):

    employee_id: int

    shift_date: date

    start_time: time

    end_time: time

    required_skill: Optional[str] = None


class ShiftUpdate(BaseModel):

    employee_id: Optional[int] = None

    shift_date: Optional[date] = None

    start_time: Optional[time] = None

    end_time: Optional[time] = None

    required_skill: Optional[str] = None


class ShiftResponse(BaseModel):

    id: int

    employee_id: int

    shift_date: date

    start_time: time

    end_time: time

    required_skill: Optional[str]

    status: str

    model_config = ConfigDict(from_attributes=True)


# ==================================
# EMERGENCY REQUEST SCHEMA
# ==================================

class EmergencyRequest(BaseModel):

    reason: str


class ReplacementApproval(BaseModel):

    employee_id: int


class EmergencyReject(BaseModel):

    reason: Optional[str] = None


# ==================================
# 4. LEAVE SCHEMAS
# ==================================

class LeaveCreate(BaseModel):
    start_date: date
    end_date: date
    reason: str


class LeaveResponse(BaseModel):

    id: int

    employee_id: int

    start_date: date

    end_date: date

    reason: Optional[str]

    status: str

    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


# ==================================
# 5. EXPENSE SCHEMAS
# ==================================

class ExpenseCreate(BaseModel):

    employee_id: int

    category: str

    description: Optional[str] = None

    amount: Decimal = Field(gt=0)



class ExpenseResponse(BaseModel):

    id: int
    employee_id: int
    employee_name: Optional[str] = None

    category: str
    description: Optional[str]
    amount: Decimal
    receipt_url: Optional[str]
    status: str
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)

# class ExpenseResponse(BaseModel):

#     id: int

#     employee_id: int

#     category: str

#     description: Optional[str]

#     amount: Decimal

#     receipt_url: Optional[str]

#     status: str

#     created_at: datetime

#     model_config = ConfigDict(from_attributes=True)



# ==================================
# USER UPDATE SCHEMA
# ==================================

class UserUpdate(BaseModel):

    username: Optional[str] = None

    email: Optional[EmailStr] = None

    role: Optional[str] = None



# EXISTING USER PROFILE SCHEMA

class ExistingEmployeeCreate(BaseModel):

    user_id: int

    employee_name: str

    phone: Optional[str] = None

    department: Optional[str] = None

    designation: Optional[str] = None

    skills: Optional[str] = None

    is_available: bool = True


# PASSWORD RESET SCHEMA

class PasswordReset(BaseModel):

    new_password: str = Field(min_length=8)


class EmployeeUpdate(BaseModel):
    employee_name: str
    phone: Optional[str] = None
    department: Optional[str] = None
    designation: Optional[str] = None
    skills: Optional[str] = None
    is_available: bool = True