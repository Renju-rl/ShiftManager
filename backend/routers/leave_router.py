# from fastapi import APIRouter, Depends, HTTPException

# from sqlalchemy.orm import Session

# from datetime import date

# from database import get_db, mongo_db

# from models import User, Employee, LeaveRequest, Shift

# from schemas import LeaveCreate, LeaveResponse

# from utils.token import get_current_user, get_current_manager


# router = APIRouter(
#     prefix="/leaves",
#     tags=["Leave Management"]
# )


# # MongoDB collection
# leave_history = mongo_db["leave_history"]


# # =========================================
# # 1. APPLY FOR LEAVE
# # =========================================

# @router.post("/", response_model=LeaveResponse)

# def apply_leave(

#     leave: LeaveCreate,

#     db: Session = Depends(get_db),

#     current_user: User = Depends(get_current_user)

# ):

#     # Find employee
#     employee = db.query(Employee).filter(

#         Employee.user_id == current_user.id

#     ).first()

#     if not employee:

#         raise HTTPException(
#             status_code=404,
#             detail="Employee profile not found"
#         )

#     # Check dates
#     if leave.start_date < date.today():

#         raise HTTPException(
#             status_code=400,
#             detail="Cannot apply for leave in the past"
#         )

#     if leave.end_date < leave.start_date:

#         raise HTTPException(
#             status_code=400,
#             detail="End date must be after start date"
#         )

#     # Check existing leave requests
#     existing_leave = db.query(LeaveRequest).filter(

#         LeaveRequest.employee_id == employee.id,

#         LeaveRequest.status.in_(["Pending", "Approved"]),

#         LeaveRequest.start_date <= leave.end_date,

#         LeaveRequest.end_date >= leave.start_date

#     ).first()

#     if existing_leave:

#         raise HTTPException(
#             status_code=400,
#             detail="Leave request already exists for these dates"
#         )

#     # Create leave
#     new_leave = LeaveRequest(

#         employee_id=employee.id,

#         start_date=leave.start_date,

#         end_date=leave.end_date,

#         reason=leave.reason,

#         status="Pending"

#     )

#     db.add(new_leave)

#     db.commit()

#     db.refresh(new_leave)

#     # Store history in MongoDB
#     leave_history.insert_one({

#         "leave_id": new_leave.id,

#         "employee_id": employee.id,

#         "action": "Leave Applied",

#         "reason": leave.reason,

#         "status": "Pending"

#     })

#     return new_leave


# # =========================================
# # 2. EMPLOYEE VIEW OWN LEAVES
# # =========================================

# @router.get("/my", response_model=list[LeaveResponse])

# def get_my_leaves(

#     db: Session = Depends(get_db),

#     current_user: User = Depends(get_current_user)

# ):

#     employee = db.query(Employee).filter(

#         Employee.user_id == current_user.id

#     ).first()

#     if not employee:

#         raise HTTPException(
#             status_code=404,
#             detail="Employee not found"
#         )

#     leaves = db.query(LeaveRequest).filter(

#         LeaveRequest.employee_id == employee.id

#     ).order_by(LeaveRequest.created_at.desc()).all()

#     return leaves


# # =========================================
# # 3. MANAGER VIEW ALL LEAVES
# # =========================================

# @router.get("/", response_model=list[LeaveResponse])

# def get_all_leaves(

#     db: Session = Depends(get_db),

#     manager: User = Depends(get_current_manager)

# ):

#     leaves = db.query(LeaveRequest).order_by(

#         LeaveRequest.created_at.desc()

#     ).all()

#     return leaves


# # =========================================
# # 4. MANAGER APPROVE LEAVE
# # =========================================

# @router.put("/{leave_id}/approve")

# def approve_leave(

#     leave_id: int,

#     db: Session = Depends(get_db),

#     manager: User = Depends(get_current_manager)

# ):

#     leave = db.query(LeaveRequest).filter(

#         LeaveRequest.id == leave_id

#     ).first()

#     if not leave:

#         raise HTTPException(
#             status_code=404,
#             detail="Leave request not found"
#         )

#     if leave.status != "Pending":

#         raise HTTPException(
#             status_code=400,
#             detail="Leave request is not pending"
#         )

#     # Check whether employee has shifts
#     existing_shifts = db.query(Shift).filter(

#         Shift.employee_id == leave.employee_id,

#         Shift.shift_date >= leave.start_date,

#         Shift.shift_date <= leave.end_date,

#         Shift.status != "Cancelled"

#     ).all()

#     if existing_shifts:

#         raise HTTPException(

#             status_code=400,

#             detail="Employee has assigned shifts during this leave period. Resolve those shifts before approving leave."

#         )

#     # Approve leave
#     leave.status = "Approved"

#     leave.reviewed_by = manager.id

#     db.commit()

#     db.refresh(leave)

#     # MongoDB history
#     leave_history.insert_one({

#         "leave_id": leave.id,

#         "employee_id": leave.employee_id,

#         "action": "Leave Approved",

#         "approved_by": manager.id,

#         "status": "Approved"

#     })

#     return {

#         "message": "Leave approved successfully",

#         "leave_id": leave.id,

#         "status": leave.status

#     }


# # =========================================
# # 5. MANAGER REJECT LEAVE
# # =========================================

# @router.put("/{leave_id}/reject")

# def reject_leave(

#     leave_id: int,

#     db: Session = Depends(get_db),

#     manager: User = Depends(get_current_manager)

# ):

#     leave = db.query(LeaveRequest).filter(

#         LeaveRequest.id == leave_id

#     ).first()

#     if not leave:

#         raise HTTPException(
#             status_code=404,
#             detail="Leave request not found"
#         )

#     if leave.status != "Pending":

#         raise HTTPException(
#             status_code=400,
#             detail="Leave request is not pending"
#         )

#     leave.status = "Rejected"

#     leave.reviewed_by = manager.id

#     db.commit()

#     # MongoDB history
#     leave_history.insert_one({

#         "leave_id": leave.id,

#         "employee_id": leave.employee_id,

#         "action": "Leave Rejected",

#         "rejected_by": manager.id,

#         "status": "Rejected"

#     })

#     return {

#         "message": "Leave rejected successfully",

#         "leave_id": leave.id,

#         "status": leave.status

#     }


# # =========================================
# # 6. VIEW SINGLE LEAVE
# # =========================================

# @router.get("/{leave_id}", response_model=LeaveResponse)

# def get_leave(

#     leave_id: int,

#     db: Session = Depends(get_db),

#     current_user: User = Depends(get_current_user)

# ):

#     leave = db.query(LeaveRequest).filter(

#         LeaveRequest.id == leave_id

#     ).first()

#     if not leave:

#         raise HTTPException(
#             status_code=404,
#             detail="Leave request not found"
#         )

#     employee = db.query(Employee).filter(

#         Employee.user_id == current_user.id

#     ).first()

#     if current_user.role != "manager":

#         if not employee or leave.employee_id != employee.id:

#             raise HTTPException(
#                 status_code=403,
#                 detail="You cannot view this leave request"
#             )

#     return leave



from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from datetime import date, datetime

from database import get_db, mongo_db
from models import User, Employee, LeaveRequest, Shift
from schemas import LeaveCreate, LeaveResponse
from utils.token import get_current_user, get_current_manager


router = APIRouter(
    prefix="/leaves",
    tags=["Leave Management"]
)

leave_history = mongo_db["leave_history"]

TOTAL_LEAVE_DAYS = 4


# =========================================
# LEAVE BALANCE CALCULATION
# =========================================

def calculate_leave_balance(db, employee_id):

    leaves = db.query(LeaveRequest).filter(
        LeaveRequest.employee_id == employee_id,
        LeaveRequest.status.in_(["Approved", "Pending"])
    ).all()

    approved_days = 0
    pending_days = 0

    for leave in leaves:

        days = (leave.end_date - leave.start_date).days + 1

        if leave.status == "Approved":
            approved_days += days

        elif leave.status == "Pending":
            pending_days += days

    return {
        "total_leaves": TOTAL_LEAVE_DAYS,
        "used_leaves": approved_days,
        "pending_leave_days": pending_days,
        "remaining_leaves": max(
            0,
            TOTAL_LEAVE_DAYS - approved_days - pending_days
        )
    }


# =========================================
# APPLY FOR LEAVE
# =========================================

@router.post("/", response_model=LeaveResponse)
def apply_leave(
    leave: LeaveCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):

    employee = db.query(Employee).filter(
        Employee.user_id == current_user.id
    ).first()

    if not employee:
        raise HTTPException(404, "Employee profile not found")

    if leave.start_date < date.today():
        raise HTTPException(400, "Cannot apply for leave in the past")

    if leave.end_date < leave.start_date:
        raise HTTPException(400, "End date must be after start date")

    existing_leave = db.query(LeaveRequest).filter(
        LeaveRequest.employee_id == employee.id,
        LeaveRequest.status.in_(["Pending", "Approved"]),
        LeaveRequest.start_date <= leave.end_date,
        LeaveRequest.end_date >= leave.start_date
    ).first()

    if existing_leave:
        raise HTTPException(
            400,
            "Leave request already exists for these dates"
        )

    requested_days = (
        leave.end_date - leave.start_date
    ).days + 1

    balance = calculate_leave_balance(db, employee.id)

    if requested_days > balance["remaining_leaves"]:
        raise HTTPException(
            400,
            f"Insufficient leave balance. Remaining leaves: {balance['remaining_leaves']}"
        )

    new_leave = LeaveRequest(
        employee_id=employee.id,
        start_date=leave.start_date,
        end_date=leave.end_date,
        reason=leave.reason,
        status="Pending"
    )

    db.add(new_leave)
    db.commit()
    db.refresh(new_leave)

    leave_history.insert_one({
        "leave_id": new_leave.id,
        "employee_id": employee.id,
        "action": "Leave Applied",
        "reason": leave.reason,
        "status": "Pending",
        "created_at": datetime.utcnow()
    })

    return new_leave


# =========================================
# EMPLOYEE LEAVE BALANCE
# =========================================

@router.get("/balance")
def get_leave_balance(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):

    employee = db.query(Employee).filter(
        Employee.user_id == current_user.id
    ).first()

    if not employee:
        raise HTTPException(404, "Employee not found")

    return calculate_leave_balance(db, employee.id)


# =========================================
# EMPLOYEE VIEW OWN LEAVES
# =========================================

@router.get("/my", response_model=list[LeaveResponse])
def get_my_leaves(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):

    employee = db.query(Employee).filter(
        Employee.user_id == current_user.id
    ).first()

    if not employee:
        raise HTTPException(404, "Employee not found")

    return db.query(LeaveRequest).filter(
        LeaveRequest.employee_id == employee.id
    ).order_by(LeaveRequest.created_at.desc()).all()


# =========================================
# MANAGER VIEW ALL LEAVES
# =========================================

@router.get("/", response_model=list[LeaveResponse])
def get_all_leaves(
    db: Session = Depends(get_db),
    manager: User = Depends(get_current_manager)
):

    return db.query(LeaveRequest).order_by(
        LeaveRequest.created_at.desc()
    ).all()


# =========================================
# MANAGER APPROVE LEAVE
# =========================================

@router.put("/{leave_id}/approve")
def approve_leave(
    leave_id: int,
    db: Session = Depends(get_db),
    manager: User = Depends(get_current_manager)
):

    leave = db.query(LeaveRequest).filter(
        LeaveRequest.id == leave_id
    ).first()

    if not leave:
        raise HTTPException(404, "Leave request not found")

    if leave.status != "Pending":
        raise HTTPException(400, "Leave request is not pending")

    existing_shifts = db.query(Shift).filter(
        Shift.employee_id == leave.employee_id,
        Shift.shift_date >= leave.start_date,
        Shift.shift_date <= leave.end_date,
        Shift.status != "Cancelled"
    ).all()

    if existing_shifts:
        raise HTTPException(
            400,
            "Employee has assigned shifts during this leave period. Resolve those shifts before approving leave."
        )

    leave.status = "Approved"
    leave.reviewed_by = manager.id

    db.commit()
    db.refresh(leave)

    leave_history.insert_one({
        "leave_id": leave.id,
        "employee_id": leave.employee_id,
        "action": "Leave Approved",
        "approved_by": manager.id,
        "status": "Approved",
        "created_at": datetime.utcnow()
    })

    return {
        "message": "Leave approved successfully",
        "leave_id": leave.id,
        "status": leave.status
    }


# =========================================
# MANAGER REJECT LEAVE
# =========================================

@router.put("/{leave_id}/reject")
def reject_leave(
    leave_id: int,
    db: Session = Depends(get_db),
    manager: User = Depends(get_current_manager)
):

    leave = db.query(LeaveRequest).filter(
        LeaveRequest.id == leave_id
    ).first()

    if not leave:
        raise HTTPException(404, "Leave request not found")

    if leave.status != "Pending":
        raise HTTPException(400, "Leave request is not pending")

    leave.status = "Rejected"
    leave.reviewed_by = manager.id

    db.commit()

    leave_history.insert_one({
        "leave_id": leave.id,
        "employee_id": leave.employee_id,
        "action": "Leave Rejected",
        "rejected_by": manager.id,
        "status": "Rejected",
        "created_at": datetime.utcnow()
    })

    return {
        "message": "Leave rejected successfully",
        "leave_id": leave.id,
        "status": leave.status
    }


# =========================================
# VIEW SINGLE LEAVE
# =========================================

@router.get("/{leave_id}", response_model=LeaveResponse)
def get_leave(
    leave_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):

    leave = db.query(LeaveRequest).filter(
        LeaveRequest.id == leave_id
    ).first()

    if not leave:
        raise HTTPException(404, "Leave request not found")

    employee = db.query(Employee).filter(
        Employee.user_id == current_user.id
    ).first()

    if current_user.role.lower() != "manager":

        if not employee or leave.employee_id != employee.id:
            raise HTTPException(403, "You cannot view this leave request")

    return leave