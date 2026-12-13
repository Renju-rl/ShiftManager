from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from schemas import EmployeeCreate, EmployeeResponse, EmployeeUpdate

from database import get_db
from models import Employee, User

from schemas import (
    EmployeeCreate,
    EmployeeResponse,
    ExistingEmployeeCreate,
    PasswordReset
)

from utils.token import get_current_manager
from utils.checking_password import hash_password


router = APIRouter(
    prefix="/employees",
    tags=["Employee Management"]
)


# ---------------------------------
# CREATE NEW EMPLOYEE
# ---------------------------------

@router.post("/create")
def create_employee(
    employee: EmployeeCreate,
    db: Session = Depends(get_db),
    manager: User = Depends(get_current_manager)
):

    existing_user = db.query(User).filter(
        User.email == employee.email
    ).first()

    if existing_user:
        raise HTTPException(
            status_code=400,
            detail="Email already registered"
        )

    try:

        new_user = User(
            username=employee.employee_name,
            email=employee.email,
            hashed_password=hash_password(employee.password),
            role="employee",
            is_active=True,
            created_by=manager.id
        )

        db.add(new_user)
        db.flush()

        new_employee = Employee(
            user_id=new_user.id,
            employee_name=employee.employee_name,
            phone=employee.phone,
            department=employee.department,
            designation=employee.designation,
            skills=employee.skills,
            is_available=employee.is_available
        )

        db.add(new_employee)

        db.commit()

        db.refresh(new_employee)

        return {
            "message": "Employee created successfully",
            "employee_id": new_employee.id,
            "user_id": new_user.id
        }

    except Exception as e:

        db.rollback()

        print("Employee creation error:", e)

        raise HTTPException(
            status_code=500,
            detail="Unable to create employee"
        )


# ---------------------------------
# ADD EXISTING USER PROFILE
# ---------------------------------

@router.post("/add-existing")
def add_existing_employee(
    employee: ExistingEmployeeCreate,
    db: Session = Depends(get_db),
    manager: User = Depends(get_current_manager)
):

    existing_user = db.query(User).filter(
        User.id == employee.user_id
    ).first()

    if not existing_user:

        raise HTTPException(
            status_code=404,
            detail="User not found"
        )

    if existing_user.role != "employee":

        raise HTTPException(
            status_code=400,
            detail="Only employee accounts can be linked"
        )

    if not existing_user.is_active:

        raise HTTPException(
            status_code=400,
            detail="This account is inactive"
        )

    existing_profile = db.query(Employee).filter(
        Employee.user_id == employee.user_id
    ).first()

    if existing_profile:

        raise HTTPException(
            status_code=400,
            detail="Employee profile already exists"
        )

    try:

        new_employee = Employee(
            user_id=existing_user.id,
            employee_name=employee.employee_name,
            phone=employee.phone,
            department=employee.department,
            designation=employee.designation,
            skills=employee.skills,
            is_available=employee.is_available
        )

        db.add(new_employee)

        # Record the manager who linked this account.
        existing_user.created_by = manager.id

        db.commit()

        db.refresh(new_employee)

        return {
            "message": "Existing user added successfully",
            "employee_id": new_employee.id
        }

    except Exception as e:

        db.rollback()

        print("Existing employee error:", e)

        raise HTTPException(
            status_code=500,
            detail="Unable to add existing employee"
        )


# ---------------------------------
# VIEW ALL ACTIVE EMPLOYEES
# ---------------------------------

@router.get("/", response_model=list[EmployeeResponse])
def get_employees(
    db: Session = Depends(get_db),
    manager: User = Depends(get_current_manager)
):
    return (
        db.query(Employee)
        .join(User, Employee.user_id == User.id)
        .filter(User.is_active == True)
        .all()
    )


# ---------------------------------
# VIEW EMPLOYEE BY ID
# ---------------------------------

@router.get("/{employee_id}", response_model=EmployeeResponse)
def get_employee(
    employee_id: int,
    db: Session = Depends(get_db),
    manager: User = Depends(get_current_manager)
):

    employee = db.query(Employee).filter(
        Employee.id == employee_id
    ).first()

    if not employee:
        raise HTTPException(
            status_code=404,
            detail="Employee not found"
        )

    return employee


# ---------------------------------
# RESET EMPLOYEE PASSWORD
# ---------------------------------

@router.put("/{employee_id}/reset-password")
def reset_employee_password(
    employee_id: int,
    data: PasswordReset,
    db: Session = Depends(get_db),
    manager: User = Depends(get_current_manager)
):

    employee = db.query(Employee).filter(
        Employee.id == employee_id
    ).first()

    if not employee:
        raise HTTPException(
            status_code=404,
            detail="Employee not found"
        )

    user = db.query(User).filter(
        User.id == employee.user_id
    ).first()

    if not user or user.role != "employee":

        raise HTTPException(
            status_code=404,
            detail="Employee account not found"
        )

    if user.created_by != manager.id:

        raise HTTPException(
            status_code=403,
            detail="You cannot manage this employee account"
        )

    user.hashed_password = hash_password(data.new_password)

    db.commit()

    return {
        "message": "Password updated successfully"
    }


# ---------------------------------
# DELETE EMPLOYEE (SOFT DELETE)
# ---------------------------------

@router.delete("/{employee_id}")
def delete_employee(
    employee_id: int,
    db: Session = Depends(get_db),
    manager: User = Depends(get_current_manager)
):

    employee = db.query(Employee).filter(
        Employee.id == employee_id
    ).first()

    if not employee:

        raise HTTPException(
            status_code=404,
            detail="Employee not found"
        )

    user = db.query(User).filter(
        User.id == employee.user_id
    ).first()

    if not user:

        raise HTTPException(
            status_code=404,
            detail="User account not found"
        )

    if user.role != "employee":

        raise HTTPException(
            status_code=400,
            detail="Cannot delete a manager account"
        )

    if user.created_by != manager.id:

        raise HTTPException(
            status_code=403,
            detail="You cannot delete this employee account"
        )

    user.is_active = False
    employee.is_available = False

    db.commit()

    return {
        "message": "Employee account deactivated successfully"
    }


@router.put("/{employee_id}")
def update_employee(
    employee_id: int,
    employee_data: EmployeeUpdate,
    db: Session = Depends(get_db),
    manager: User = Depends(get_current_manager)
):
    employee = db.query(Employee).filter(
        Employee.id == employee_id
    ).first()

    if not employee:
        raise HTTPException(status_code=404, detail="Employee not found")

    employee.employee_name = employee_data.employee_name
    employee.phone = employee_data.phone
    employee.department = employee_data.department
    employee.designation = employee_data.designation
    employee.skills = employee_data.skills
    employee.is_available = employee_data.is_available

    user = db.query(User).filter(User.id == employee.user_id).first()

    if user:
        user.username = employee_data.employee_name

    db.commit()

    return {"message": "Employee updated successfully"}


@router.delete("/{employee_id}")
def delete_employee(
    employee_id: int,
    db: Session = Depends(get_db),
    manager: User = Depends(get_current_manager)
):
    employee = db.query(Employee).filter(
        Employee.id == employee_id
    ).first()

    if not employee:
        raise HTTPException(status_code=404, detail="Employee not found")

    user = db.query(User).filter(
        User.id == employee.user_id
    ).first()

    if user:
        user.is_active = False

    employee.is_available = False

    db.commit()

    return {"message": "Employee deleted successfully"}