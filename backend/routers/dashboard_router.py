# from fastapi import APIRouter, Depends
# from sqlalchemy.orm import Session
# from sqlalchemy import func
# from datetime import date


# from database import get_db, mongo_db
# from models import User, Employee, Shift, LeaveRequest, ExpenseClaim
# from utils.token import get_current_user, get_current_manager

# router = APIRouter(
#     prefix="/dashboard",
#     tags=["Dashboard"]
# )

# replacement_requests = mongo_db["replacement_requests"]


# # ==================================
# # MANAGER DASHBOARD
# # ==================================

# @router.get("/manager")
# def manager_dashboard(
#     db: Session = Depends(get_db),
#     manager: User = Depends(get_current_manager)
# ):

#     today = date.today()

#     # Group employees by department
#     all_employees = db.query(Employee).order_by(
#         Employee.employee_name
#     ).all()

#     department_groups = {}

#     for employee in all_employees:

#         department = employee.department or "Unassigned"

#         if department not in department_groups:
#             department_groups[department] = []

#         department_groups[department].append({
#             "id": employee.id,
#             "name": employee.employee_name,
#             "designation": employee.designation,
#             "phone": employee.phone,
#             "skills": employee.skills,
#             "availability": employee.is_available
#         })

#     department_categories = []

#     for department, employees in department_groups.items():

#         department_categories.append({
#             "department": department,
#             "total_employees": len(employees),
#             "employees": employees
#         })

#     return {

#         "total_employees": db.query(Employee).count(),

#         "available_employees": db.query(Employee).filter(
#             Employee.is_available == True
#         ).count(),

#         "today_shifts": db.query(Shift).filter(
#             Shift.shift_date == today,
#             Shift.status != "Cancelled"
#         ).count(),

#         "pending_leaves": db.query(LeaveRequest).filter(
#             LeaveRequest.status == "Pending"
#         ).count(),

#         "employees_on_leave": db.query(
#             func.count(func.distinct(LeaveRequest.employee_id))
#         ).filter(
#             LeaveRequest.status == "Approved",
#             LeaveRequest.start_date <= today,
#             LeaveRequest.end_date >= today
#         ).scalar(),

#         "pending_expenses": db.query(ExpenseClaim).filter(
#             ExpenseClaim.status == "Pending"
#         ).count(),

#         "pending_emergencies": replacement_requests.count_documents({
#             "status": "Pending"
#         }),

#         "department_categories": department_categories
#     }


# # ==================================
# # EMPLOYEE DASHBOARD
# # ==================================

# @router.get("/employee")
# def employee_dashboard(
#     db: Session = Depends(get_db),
#     current_user: User = Depends(get_current_user)
# ):

#     employee = db.query(Employee).filter(
#         Employee.user_id == current_user.id
#     ).first()

#     if not employee:
#         return {
#             "message": "Employee profile not found"
#         }

#     today = date.today()

#     return {

#         "employee_name": employee.employee_name,

#         "upcoming_shifts": db.query(Shift).filter(
#             Shift.employee_id == employee.id,
#             Shift.shift_date >= today,
#             Shift.status != "Cancelled"
#         ).count(),

#         "total_leave_requests": db.query(LeaveRequest).filter(
#             LeaveRequest.employee_id == employee.id
#         ).count(),

#         "total_expense_claims": db.query(ExpenseClaim).filter(
#             ExpenseClaim.employee_id == employee.id
#         ).count(),

#         "pending_leaves": db.query(LeaveRequest).filter(
#             LeaveRequest.employee_id == employee.id,
#             LeaveRequest.status == "Pending"
#         ).count(),

#         "pending_expenses": db.query(ExpenseClaim).filter(
#             ExpenseClaim.employee_id == employee.id,
#             ExpenseClaim.status == "Pending"
#         ).count()
#     }




from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import func
from datetime import date

from routers.leave_router import calculate_leave_balance
from database import get_db, mongo_db
from models import User, Employee, Shift, LeaveRequest, ExpenseClaim
from utils.token import get_current_user, get_current_manager

router = APIRouter(
    prefix="/dashboard",
    tags=["Dashboard"]
)

replacement_requests = mongo_db["replacement_requests"]


# ==================================
# MANAGER DASHBOARD
# ==================================

@router.get("/manager")
def manager_dashboard(
    db: Session = Depends(get_db),
    manager: User = Depends(get_current_manager)
):

    today = date.today()

    all_employees = db.query(Employee).order_by(
        Employee.employee_name
    ).all()

    department_groups = {}

    for employee in all_employees:

        department = employee.department or "Unassigned"

        if department not in department_groups:
            department_groups[department] = []

        department_groups[department].append({
            "id": employee.id,
            "name": employee.employee_name,
            "designation": employee.designation,
            "phone": employee.phone,
            "skills": employee.skills,
            "availability": employee.is_available
        })

    department_categories = []

    for department, employees in department_groups.items():

        department_categories.append({
            "department": department,
            "total_employees": len(employees),
            "employees": employees
        })

    return {

        "total_employees": db.query(Employee).count(),

        "available_employees": db.query(Employee).filter(
            Employee.is_available == True
        ).count(),

        "today_shifts": db.query(Shift).filter(
            Shift.shift_date == today,
            Shift.status != "Cancelled"
        ).count(),

        "pending_leaves": db.query(LeaveRequest).filter(
            LeaveRequest.status == "Pending"
        ).count(),

        "employees_on_leave": db.query(
            func.count(func.distinct(LeaveRequest.employee_id))
        ).filter(
            LeaveRequest.status == "Approved",
            LeaveRequest.start_date <= today,
            LeaveRequest.end_date >= today
        ).scalar(),

        "pending_expenses": db.query(ExpenseClaim).filter(
            ExpenseClaim.status == "Pending"
        ).count(),

        "pending_emergencies": replacement_requests.count_documents({
            "status": "Pending"
        }),

        "department_categories": department_categories
    }


# ==================================
# EMPLOYEE DASHBOARD
# ==================================

@router.get("/employee")
def employee_dashboard(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):

    employee = db.query(Employee).filter(
        Employee.user_id == current_user.id
    ).first()

    if not employee:
        return {
            "message": "Employee profile not found"
        }

    today = date.today()

    # Calculate leave balance after finding employee
    leave_balance = calculate_leave_balance(db, employee.id)

    return {

        "employee_name": employee.employee_name,

        "upcoming_shifts": db.query(Shift).filter(
            Shift.employee_id == employee.id,
            Shift.shift_date >= today,
            Shift.status != "Cancelled"
        ).count(),

        "total_leave_requests": db.query(LeaveRequest).filter(
            LeaveRequest.employee_id == employee.id
        ).count(),

        "total_expense_claims": db.query(ExpenseClaim).filter(
            ExpenseClaim.employee_id == employee.id
        ).count(),

        "pending_leaves": db.query(LeaveRequest).filter(
            LeaveRequest.employee_id == employee.id,
            LeaveRequest.status == "Pending"
        ).count(),

        "pending_expenses": db.query(ExpenseClaim).filter(
            ExpenseClaim.employee_id == employee.id,
            ExpenseClaim.status == "Pending"
        ).count(),

        "total_leaves": leave_balance["total_leaves"],

        "used_leaves": leave_balance["used_leaves"],

        "remaining_leaves": leave_balance["remaining_leaves"]
    }
