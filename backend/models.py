from sqlalchemy import Column, Integer, String, Boolean, ForeignKey, Date, Time, DateTime, Text, Numeric
from sqlalchemy.orm import relationship
from datetime import datetime
from database import Base

# ==================================
# 1. USER TABLE
# ==================================

class User(Base):

    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)

    username = Column(String(100), nullable=False)

    email = Column(String(150), unique=True, nullable=False)

    hashed_password = Column(String(255), nullable=False)

    role = Column(String(50), nullable=False)

    is_active = Column(Boolean, default=True)

    created_by = Column(Integer, ForeignKey("users.id"), nullable=True)

    created_at = Column(DateTime, default=datetime.utcnow)


# ==================================
# 2. EMPLOYEE TABLE
# ==================================

class Employee(Base):

    __tablename__ = "employees"

    id = Column(Integer, primary_key=True, index=True)

    user_id = Column(Integer, ForeignKey("users.id"), unique=True)

    employee_name = Column(String(150), nullable=False)

    phone = Column(String(20))

    department = Column(String(100))

    designation = Column(String(100))

    skills = Column(Text)

    is_available = Column(Boolean, default=True)

    created_at = Column(DateTime, default=datetime.utcnow)


# ==================================
# 3. SHIFT TABLE
# ==================================

class Shift(Base):

    __tablename__ = "shifts"

    id = Column(Integer, primary_key=True, index=True)

    employee_id = Column(Integer, ForeignKey("employees.id"))

    shift_date = Column(Date, nullable=False)

    start_time = Column(Time, nullable=False)

    end_time = Column(Time, nullable=False)

    required_skill = Column(String(150))

    status = Column(String(50), default="Assigned")
    # Assigned, Swap Requested, Completed

    created_by = Column(Integer, ForeignKey("users.id"))

    created_at = Column(DateTime, default=datetime.utcnow)


# ==================================
# 4. LEAVE REQUEST TABLE
# ==================================

class LeaveRequest(Base):

    __tablename__ = "leave_requests"

    id = Column(Integer, primary_key=True, index=True)

    employee_id = Column(Integer, ForeignKey("employees.id"))

    start_date = Column(Date)

    end_date = Column(Date)

    reason = Column(Text)

    status = Column(String(50), default="Pending")

    reviewed_by = Column(Integer, ForeignKey("users.id"), nullable=True)

    created_at = Column(DateTime, default=datetime.utcnow)


# ==================================
# 5. EXPENSE CLAIM TABLE
# ==================================

class ExpenseClaim(Base):

    __tablename__ = "expense_claims"

    id = Column(Integer, primary_key=True, index=True)

    employee_id = Column(Integer, ForeignKey("employees.id"))

    category = Column(String(100))

    description = Column(Text)

    amount = Column(Numeric(10, 2))

    receipt_url = Column(String(255), nullable=True)

    status = Column(String(50), default="Pending")

    reviewed_by = Column(Integer, ForeignKey("users.id"), nullable=True)

    created_at = Column(DateTime, default=datetime.utcnow)