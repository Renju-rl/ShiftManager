from fastapi import APIRouter, Depends, HTTPException

from sqlalchemy.orm import Session

from bson import ObjectId

from datetime import datetime

from database import get_db, mongo_db

from models import User, Employee, Shift



from schemas import (
    ShiftCreate,
    ShiftUpdate,
    ShiftResponse,
    EmergencyRequest,
    ReplacementApproval,
    EmergencyReject
)

from utils.token import get_current_user, get_current_manager

from services.shift_replacement import find_replacements


router = APIRouter(
    prefix="/shifts",
    tags=["Shift Management"]
)


# MongoDB collections
replacement_requests = mongo_db["replacement_requests"]

shift_history = mongo_db["shift_history"]

notifications = mongo_db["notifications"]

# =========================================
# 1. CREATE SHIFT
# =========================================

@router.post("/", response_model=ShiftResponse)

def create_shift(
    shift: ShiftCreate,
    db: Session = Depends(get_db),
    manager: User = Depends(get_current_manager)
):

    employee = db.query(Employee).filter(
        Employee.id == shift.employee_id
    ).first()

    if not employee:

        raise HTTPException(
            status_code=404,
            detail="Employee not found"
        )

    if shift.start_time >= shift.end_time:

        raise HTTPException(
            status_code=400,
            detail="End time must be after start time"
        )

    # Check existing shift conflicts
    existing = db.query(Shift).filter(
        Shift.employee_id == shift.employee_id,
        Shift.shift_date == shift.shift_date,
        Shift.status != "Cancelled",
        Shift.start_time < shift.end_time,
        Shift.end_time > shift.start_time
    ).first()

    if existing:

        raise HTTPException(
            status_code=400,
            detail="Employee already has a shift at this time"
        )

    new_shift = Shift(
        employee_id=shift.employee_id,
        shift_date=shift.shift_date,
        start_time=shift.start_time,
        end_time=shift.end_time,
        required_skill=shift.required_skill,
        created_by=manager.id
    )

    db.add(new_shift)

    db.commit()

    db.refresh(new_shift)

    return new_shift


# =========================================
# 2. MANAGER VIEW ALL SHIFTS
# =========================================

@router.get("/", response_model=list[ShiftResponse])

def get_all_shifts(
    db: Session = Depends(get_db),
    manager: User = Depends(get_current_manager)
):

    shifts = db.query(Shift).all()

    return shifts


# =========================================
# 3. EMPLOYEE VIEW OWN SHIFTS
# =========================================

@router.get("/my", response_model=list[ShiftResponse])

def get_my_shifts(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):

    employee = db.query(Employee).filter(
        Employee.user_id == current_user.id
    ).first()

    if not employee:

        raise HTTPException(
            status_code=404,
            detail="Employee profile not found"
        )

    shifts = db.query(Shift).filter(
        Shift.employee_id == employee.id
    ).all()

    return shifts


# =========================================
# 4. UPDATE SHIFT
# =========================================

@router.put("/{shift_id}", response_model=ShiftResponse)

def update_shift(
    shift_id: int,
    shift_data: ShiftUpdate,
    db: Session = Depends(get_db),
    manager: User = Depends(get_current_manager)
):

    shift = db.query(Shift).filter(
        Shift.id == shift_id
    ).first()

    if not shift:

        raise HTTPException(
            status_code=404,
            detail="Shift not found"
        )

    data = shift_data.model_dump(exclude_unset=True)

    for key, value in data.items():

        setattr(shift, key, value)

    if shift.start_time >= shift.end_time:

        raise HTTPException(
            status_code=400,
            detail="End time must be after start time"
        )

    db.commit()

    db.refresh(shift)

    return shift


# =========================================
# 5. DELETE SHIFT
# =========================================

@router.delete("/{shift_id}")

def delete_shift(
    shift_id: int,
    db: Session = Depends(get_db),
    manager: User = Depends(get_current_manager)
):

    shift = db.query(Shift).filter(
        Shift.id == shift_id
    ).first()

    if not shift:

        raise HTTPException(
            status_code=404,
            detail="Shift not found"
        )

    db.delete(shift)

    db.commit()

    return {
        "message": "Shift deleted successfully"
    }


# =========================================
# 6. EMPLOYEE EMERGENCY REQUEST
# =========================================

@router.post("/{shift_id}/emergency")

def emergency_request(
    shift_id: int,
    request: EmergencyRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):

    employee = db.query(Employee).filter(
        Employee.user_id == current_user.id
    ).first()

    if not employee:

        raise HTTPException(
            status_code=404,
            detail="Employee profile not found"
        )

    shift = db.query(Shift).filter(
        Shift.id == shift_id,
        Shift.employee_id == employee.id
    ).first()

    if not shift:

        raise HTTPException(
            status_code=404,
            detail="Your shift was not found"
        )

    if shift.status != "Assigned":

        raise HTTPException(
            status_code=400,
            detail="This shift is not available for emergency requests"
        )

    # Find suitable employees
    candidates = find_replacements(db, shift)

    # Store request in MongoDB
    result = replacement_requests.insert_one({

        "shift_id": shift.id,

        "requested_by": employee.id,

        "reason": request.reason,

        "candidates": candidates,

        "recommended_employee_id": (
            candidates[0]["employee_id"] if candidates else None
        ),

        "status": "Pending" if candidates else "No Candidate",

        "created_at": datetime.utcnow()

    })

    return {

        "message": "Emergency request submitted",

        "request_id": str(result.inserted_id),

        "recommended_employee": candidates[0] if candidates else None,

        "all_candidates": candidates

    }


# =========================================
# 7. MANAGER VIEW EMERGENCY REQUESTS
# =========================================

@router.get("/emergency/requests")

def get_emergency_requests(
    manager: User = Depends(get_current_manager)
):

    requests = list(
        replacement_requests.find().sort("created_at", -1)
    )

    for request in requests:

        request["_id"] = str(request["_id"])

    return requests


# =========================================
# 8. MANAGER APPROVE REPLACEMENT
# =========================================

# @router.post("/emergency/{request_id}/approve")

# def approve_replacement(
#     request_id: str,
#     approval: ReplacementApproval,
#     db: Session = Depends(get_db),
#     manager: User = Depends(get_current_manager)
# ):

#     if not ObjectId.is_valid(request_id):

#         raise HTTPException(
#             status_code=400,
#             detail="Invalid request ID"
#         )

#     request = replacement_requests.find_one({
#         "_id": ObjectId(request_id)
#     })

#     if not request:

#         raise HTTPException(
#             status_code=404,
#             detail="Emergency request not found"
#         )

#     if request["status"] != "Pending":

#         raise HTTPException(
#             status_code=400,
#             detail="Request is no longer pending"
#         )

#     # Check whether selected employee was recommended
#     candidate_ids = [
#         candidate["employee_id"]
#         for candidate in request["candidates"]
#     ]

#     if approval.employee_id not in candidate_ids:

#         raise HTTPException(
#             status_code=400,
#             detail="Employee is not in the recommended list"
#         )

#     shift = db.query(Shift).filter(
#         Shift.id == request["shift_id"]
#     ).first()

#     if not shift or shift.status != "Assigned":

#         raise HTTPException(
#             status_code=400,
#             detail="Original shift is no longer available"
#         )

#     # Recheck employee eligibility before approval
#     candidates = find_replacements(db, shift)

#     selected = next(
#         (
#             candidate for candidate in candidates
#             if candidate["employee_id"] == approval.employee_id
#         ),
#         None
#     )

#     if not selected:

#         raise HTTPException(
#             status_code=400,
#             detail="Selected employee is no longer eligible"
#         )

#     old_employee_id = shift.employee_id

#     # Assign replacement
#     shift.employee_id = approval.employee_id

#     db.commit()

#     # Store history in MongoDB
#     shift_history.insert_one({

#         "shift_id": shift.id,

#         "old_employee_id": old_employee_id,

#         "new_employee_id": approval.employee_id,

#         "approved_by": manager.id,

#         "reason": request["reason"],

#         "changed_at": datetime.utcnow()

#     })

#     # Update emergency request
#     replacement_requests.update_one(

#         {"_id": ObjectId(request_id)},

#         {
#             "$set": {
#                 "status": "Approved",
#                 "approved_employee_id": approval.employee_id,
#                 "approved_by": manager.id,
#                 "approved_at": datetime.utcnow()
#             }
#         }

#     )

    

#     return {

#         "message": "Replacement approved successfully",

#         "old_employee_id": old_employee_id,

#         "new_employee_id": approval.employee_id

#     }



@router.post("/emergency/{request_id}/approve")
def approve_replacement(
    request_id: str,
    approval: ReplacementApproval,
    db: Session = Depends(get_db),
    manager: User = Depends(get_current_manager)
):

    if not ObjectId.is_valid(request_id):
        raise HTTPException(status_code=400, detail="Invalid request ID")

    request = replacement_requests.find_one({
        "_id": ObjectId(request_id)
    })

    if not request:
        raise HTTPException(status_code=404, detail="Emergency request not found")

    if request["status"] != "Pending":
        raise HTTPException(status_code=400, detail="Request is no longer pending")

    candidate_ids = [
        candidate["employee_id"]
        for candidate in request["candidates"]
    ]

    if approval.employee_id not in candidate_ids:
        raise HTTPException(
            status_code=400,
            detail="Employee is not in the recommended list"
        )

    shift = db.query(Shift).filter(
        Shift.id == request["shift_id"]
    ).first()

    if not shift or shift.status != "Assigned":
        raise HTTPException(
            status_code=400,
            detail="Original shift is no longer available"
        )

    candidates = find_replacements(db, shift)

    selected = next(
        (
            candidate for candidate in candidates
            if candidate["employee_id"] == approval.employee_id
        ),
        None
    )

    if not selected:
        raise HTTPException(
            status_code=400,
            detail="Selected employee is no longer eligible"
        )

    old_employee_id = shift.employee_id

    # Assign replacement
    shift.employee_id = approval.employee_id
    db.commit()

    # Save shift history
    shift_history.insert_one({
        "shift_id": shift.id,
        "old_employee_id": old_employee_id,
        "new_employee_id": approval.employee_id,
        "approved_by": manager.id,
        "reason": request["reason"],
        "changed_at": datetime.utcnow()
    })

    # Update emergency request
    replacement_requests.update_one(
        {"_id": ObjectId(request_id)},
        {
            "$set": {
                "status": "Approved",
                "approved_employee_id": approval.employee_id,
                "approved_by": manager.id,
                "approved_at": datetime.utcnow()
            }
        }
    )

    # Notify original employee
    original_employee = db.query(Employee).filter(
        Employee.id == request["requested_by"]
    ).first()

    if original_employee:
        notifications.insert_one({
            "user_id": original_employee.user_id,
            "title": "Emergency Request Approved",
            "message": f"Your emergency request for Shift {shift.id} has been approved.",
            "is_read": False,
            "created_at": datetime.utcnow()
        })

    # Notify replacement employee
    replacement_employee = db.query(Employee).filter(
        Employee.id == approval.employee_id
    ).first()

    if replacement_employee:
        notifications.insert_one({
            "user_id": replacement_employee.user_id,
            "title": "New Shift Assigned",
            "message": f"You have been assigned Shift {shift.id} as a replacement.",
            "is_read": False,
            "created_at": datetime.utcnow()
        })

    return {
        "message": "Replacement approved successfully",
        "old_employee_id": old_employee_id,
        "new_employee_id": approval.employee_id
    }


# =========================================
# 9. MANAGER REJECT EMERGENCY REQUEST
# =========================================

# @router.post("/emergency/{request_id}/reject")

# def reject_replacement(
#     request_id: str,
#     reject: EmergencyReject,
#     manager: User = Depends(get_current_manager)
# ):

#     if not ObjectId.is_valid(request_id):

#         raise HTTPException(
#             status_code=400,
#             detail="Invalid request ID"
#         )

#     request = replacement_requests.find_one({
#         "_id": ObjectId(request_id)
#     })

#     if not request:

#         raise HTTPException(
#             status_code=404,
#             detail="Request not found"
#         )

#     if request["status"] != "Pending":

#         raise HTTPException(
#             status_code=400,
#             detail="Request is no longer pending"
#         )

#     replacement_requests.update_one(

#         {"_id": ObjectId(request_id)},

#         {
#             "$set": {
#                 "status": "Rejected",
#                 "rejected_by": manager.id,
#                 "rejection_reason": reject.reason,
#                 "rejected_at": datetime.utcnow()
#             }
#         }

#     )

#     return {
#         "message": "Emergency request rejected"
#     }



@router.post("/emergency/{request_id}/reject")
def reject_replacement(
    request_id: str,
    reject: EmergencyReject,
    db: Session = Depends(get_db),
    manager: User = Depends(get_current_manager)
):

    if not ObjectId.is_valid(request_id):
        raise HTTPException(status_code=400, detail="Invalid request ID")

    request = replacement_requests.find_one({
        "_id": ObjectId(request_id)
    })

    if not request:
        raise HTTPException(status_code=404, detail="Request not found")

    if request["status"] != "Pending":
        raise HTTPException(status_code=400, detail="Request is no longer pending")

    replacement_requests.update_one(
        {"_id": ObjectId(request_id)},
        {
            "$set": {
                "status": "Rejected",
                "rejected_by": manager.id,
                "rejection_reason": reject.reason,
                "rejected_at": datetime.utcnow()
            }
        }
    )

    # Notify original employee
    employee = db.query(Employee).filter(
        Employee.id == request["requested_by"]
    ).first()

    if employee:
        notifications.insert_one({
            "user_id": employee.user_id,
            "title": "Emergency Request Rejected",
            "message": f"Your emergency request for Shift {request['shift_id']} has been rejected. Reason: {reject.reason or 'Not specified'}",
            "is_read": False,
            "created_at": datetime.utcnow()
        })

    return {
        "message": "Emergency request rejected"
    }