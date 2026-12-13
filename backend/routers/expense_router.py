# from fastapi import (
#     APIRouter,
#     Depends,
#     HTTPException,
#     UploadFile,
#     File,
#     Form
# )

# from sqlalchemy.orm import Session

# from decimal import Decimal

# from datetime import datetime

# from pathlib import Path

# from uuid import uuid4

# from database import get_db, mongo_db

# from models import User, Employee, ExpenseClaim

# from schemas import ExpenseResponse

# from utils.token import get_current_user, get_current_manager


# router = APIRouter(
#     prefix="/expenses",
#     tags=["Expense Management"]
# )


# # MongoDB collection
# expense_history = mongo_db["expense_history"]


# # Upload folder
# UPLOAD_FOLDER = Path("uploads")

# UPLOAD_FOLDER.mkdir(exist_ok=True)


# # Allowed file extensions
# ALLOWED_EXTENSIONS = [".pdf", ".jpg", ".jpeg", ".png"]


# # =========================================
# # 1. SUBMIT EXPENSE
# # =========================================

# @router.post("/", response_model=ExpenseResponse)

# async def submit_expense(

#     category: str = Form(...),

#     description: str = Form(...),

#     amount: Decimal = Form(...),

#     receipt: UploadFile | None = File(None),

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
#             detail="Employee not found"
#         )

#     # Validate amount
#     if amount <= 0:

#         raise HTTPException(
#             status_code=400,
#             detail="Amount must be greater than zero"
#         )

#     receipt_url = None

#     # Upload receipt
#     if receipt:

#         extension = Path(receipt.filename or "").suffix.lower()

#         if extension not in ALLOWED_EXTENSIONS:

#             raise HTTPException(

#                 status_code=400,

#                 detail="Only PDF, JPG, JPEG and PNG files are allowed"

#             )

#         if receipt.content_type not in [
#             "application/pdf",
#             "image/jpeg",
#             "image/png"
#         ]:

#             raise HTTPException(
#                 status_code=400,
#                 detail="Invalid receipt file type"
#             )

#         file_data = await receipt.read()

#         if len(file_data) > 5 * 1024 * 1024:

#             raise HTTPException(
#                 status_code=400,
#                 detail="Receipt must be smaller than 5 MB"
#             )

#         # Generate unique filename
#         filename = str(uuid4()) + extension

#         file_path = UPLOAD_FOLDER / filename

#         with open(file_path, "wb") as file:

#             file.write(file_data)

#         receipt_url = f"/uploads/{filename}"

#     # Create expense
#     new_expense = ExpenseClaim(

#         employee_id=employee.id,

#         category=category,

#         description=description,

#         amount=amount,

#         receipt_url=receipt_url,

#         status="Pending"

#     )

#     db.add(new_expense)

#     db.commit()

#     db.refresh(new_expense)

#     # MongoDB history
#     expense_history.insert_one({

#         "expense_id": new_expense.id,

#         "employee_id": employee.id,

#         "action": "Expense Submitted",

#         "category": category,

#         "amount": float(amount),

#         "status": "Pending",

#         "created_at": datetime.utcnow()

#     })

#     return new_expense


# # =========================================
# # 2. EMPLOYEE VIEW OWN EXPENSES
# # =========================================

# @router.get("/my", response_model=list[ExpenseResponse])

# def get_my_expenses(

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

#     expenses = db.query(ExpenseClaim).filter(

#         ExpenseClaim.employee_id == employee.id

#     ).order_by(ExpenseClaim.created_at.desc()).all()

#     return expenses


# # =========================================
# # 3. MANAGER VIEW ALL EXPENSES
# # =========================================

# @router.get("/", response_model=list[ExpenseResponse])

# def get_all_expenses(

#     db: Session = Depends(get_db),

#     manager: User = Depends(get_current_manager)

# ):

#     expenses = db.query(ExpenseClaim).order_by(

#         ExpenseClaim.created_at.desc()

#     ).all()

#     return expenses


# # =========================================
# # 4. MANAGER APPROVE EXPENSE
# # =========================================

# @router.put("/{expense_id}/approve")

# def approve_expense(

#     expense_id: int,

#     db: Session = Depends(get_db),

#     manager: User = Depends(get_current_manager)

# ):

#     expense = db.query(ExpenseClaim).filter(

#         ExpenseClaim.id == expense_id

#     ).first()

#     if not expense:

#         raise HTTPException(
#             status_code=404,
#             detail="Expense not found"
#         )

#     if expense.status != "Pending":

#         raise HTTPException(
#             status_code=400,
#             detail="Expense is not pending"
#         )

#     expense.status = "Approved"

#     expense.reviewed_by = manager.id

#     db.commit()

#     db.refresh(expense)

#     # MongoDB history
#     expense_history.insert_one({

#         "expense_id": expense.id,

#         "employee_id": expense.employee_id,

#         "action": "Expense Approved",

#         "approved_by": manager.id,

#         "amount": float(expense.amount),

#         "status": "Approved",

#         "created_at": datetime.utcnow()

#     })

#     return {

#         "message": "Expense approved successfully",

#         "expense_id": expense.id,

#         "status": expense.status

#     }


# # =========================================
# # 5. MANAGER REJECT EXPENSE
# # =========================================

# @router.put("/{expense_id}/reject")

# def reject_expense(

#     expense_id: int,

#     db: Session = Depends(get_db),

#     manager: User = Depends(get_current_manager)

# ):

#     expense = db.query(ExpenseClaim).filter(

#         ExpenseClaim.id == expense_id

#     ).first()

#     if not expense:

#         raise HTTPException(
#             status_code=404,
#             detail="Expense not found"
#         )

#     if expense.status != "Pending":

#         raise HTTPException(
#             status_code=400,
#             detail="Expense is not pending"
#         )

#     expense.status = "Rejected"

#     expense.reviewed_by = manager.id

#     db.commit()

#     db.refresh(expense)

#     # MongoDB history
#     expense_history.insert_one({

#         "expense_id": expense.id,

#         "employee_id": expense.employee_id,

#         "action": "Expense Rejected",

#         "rejected_by": manager.id,

#         "amount": float(expense.amount),

#         "status": "Rejected",

#         "created_at": datetime.utcnow()

#     })

#     return {

#         "message": "Expense rejected successfully",

#         "expense_id": expense.id,

#         "status": expense.status

#     }


# # =========================================
# # 6. VIEW SINGLE EXPENSE
# # =========================================

# @router.get("/{expense_id}", response_model=ExpenseResponse)

# def get_expense(

#     expense_id: int,

#     db: Session = Depends(get_db),

#     current_user: User = Depends(get_current_user)

# ):

#     expense = db.query(ExpenseClaim).filter(

#         ExpenseClaim.id == expense_id

#     ).first()

#     if not expense:

#         raise HTTPException(
#             status_code=404,
#             detail="Expense not found"
#         )

#     employee = db.query(Employee).filter(

#         Employee.user_id == current_user.id

#     ).first()

#     if current_user.role != "manager":

#         if not employee or expense.employee_id != employee.id:

#             raise HTTPException(
#                 status_code=403,
#                 detail="You cannot view this expense"
#             )

#     return expense






from fastapi import (
    APIRouter,
    Depends,
    HTTPException,
    UploadFile,
    File,
    Form
)

from sqlalchemy.orm import Session
from decimal import Decimal
from datetime import datetime
from pathlib import Path
from uuid import uuid4

from database import get_db, mongo_db
from models import User, Employee, ExpenseClaim
from schemas import ExpenseResponse
from utils.token import get_current_user, get_current_manager


router = APIRouter(
    prefix="/expenses",
    tags=["Expense Management"]
)

expense_history = mongo_db["expense_history"]

UPLOAD_FOLDER = Path("uploads")
UPLOAD_FOLDER.mkdir(exist_ok=True)

ALLOWED_EXTENSIONS = [".pdf", ".jpg", ".jpeg", ".png"]


# =========================================
# 1. SUBMIT EXPENSE
# =========================================

@router.post("/", response_model=ExpenseResponse)
async def submit_expense(
    category: str = Form(...),
    description: str = Form(...),
    amount: Decimal = Form(...),
    receipt: UploadFile | None = File(None),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):

    employee = db.query(Employee).filter(
        Employee.user_id == current_user.id
    ).first()

    if not employee:
        raise HTTPException(404, "Employee not found")

    if amount <= 0:
        raise HTTPException(400, "Amount must be greater than zero")

    receipt_url = None

    if receipt and receipt.filename:

        extension = Path(receipt.filename).suffix.lower()

        if extension not in ALLOWED_EXTENSIONS:
            raise HTTPException(
                400,
                "Only PDF, JPG, JPEG and PNG files are allowed"
            )

        if receipt.content_type not in [
            "application/pdf",
            "image/jpeg",
            "image/png"
        ]:
            raise HTTPException(400, "Invalid receipt file type")

        file_data = await receipt.read()

        if len(file_data) > 5 * 1024 * 1024:
            raise HTTPException(400, "Receipt must be smaller than 5 MB")

        filename = str(uuid4()) + extension
        file_path = UPLOAD_FOLDER / filename

        with open(file_path, "wb") as file:
            file.write(file_data)

        receipt_url = f"/uploads/{filename}"

    new_expense = ExpenseClaim(
        employee_id=employee.id,
        category=category,
        description=description,
        amount=amount,
        receipt_url=receipt_url,
        status="Pending"
    )

    db.add(new_expense)
    db.commit()
    db.refresh(new_expense)

    expense_history.insert_one({
        "expense_id": new_expense.id,
        "employee_id": employee.id,
        "action": "Expense Submitted",
        "category": category,
        "amount": float(amount),
        "status": "Pending",
        "created_at": datetime.utcnow()
    })

    return new_expense


# =========================================
# 2. EMPLOYEE VIEW OWN EXPENSES
# =========================================

@router.get("/my", response_model=list[ExpenseResponse])
def get_my_expenses(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):

    employee = db.query(Employee).filter(
        Employee.user_id == current_user.id
    ).first()

    if not employee:
        raise HTTPException(404, "Employee not found")

    expenses = db.query(ExpenseClaim).filter(
        ExpenseClaim.employee_id == employee.id
    ).order_by(
        ExpenseClaim.created_at.desc()
    ).all()

    return expenses


# =========================================
# 3. MANAGER VIEW ALL EXPENSES
# =========================================

@router.get("/", response_model=list[ExpenseResponse])
def get_all_expenses(
    db: Session = Depends(get_db),
    manager: User = Depends(get_current_manager)
):

    expenses = db.query(ExpenseClaim).order_by(
        ExpenseClaim.created_at.desc()
    ).all()

    result = []

    for expense in expenses:

        employee = db.query(Employee).filter(
            Employee.id == expense.employee_id
        ).first()

        result.append({
            "id": expense.id,
            "employee_id": expense.employee_id,
            "employee_name": employee.employee_name if employee else "Unknown",
            "category": expense.category,
            "description": expense.description,
            "amount": expense.amount,
            "receipt_url": expense.receipt_url,
            "status": expense.status,
            "created_at": expense.created_at
        })

    return result


# =========================================
# 4. MANAGER APPROVE EXPENSE
# =========================================

@router.put("/{expense_id}/approve")
def approve_expense(
    expense_id: int,
    db: Session = Depends(get_db),
    manager: User = Depends(get_current_manager)
):

    expense = db.query(ExpenseClaim).filter(
        ExpenseClaim.id == expense_id
    ).first()

    if not expense:
        raise HTTPException(404, "Expense not found")

    if expense.status != "Pending":
        raise HTTPException(400, "Expense is not pending")

    expense.status = "Approved"
    expense.reviewed_by = manager.id

    db.commit()
    db.refresh(expense)

    expense_history.insert_one({
        "expense_id": expense.id,
        "employee_id": expense.employee_id,
        "action": "Expense Approved",
        "approved_by": manager.id,
        "amount": float(expense.amount),
        "status": "Approved",
        "created_at": datetime.utcnow()
    })

    return {
        "message": "Expense approved successfully",
        "expense_id": expense.id,
        "status": expense.status
    }


# =========================================
# 5. MANAGER REJECT EXPENSE
# =========================================

@router.put("/{expense_id}/reject")
def reject_expense(
    expense_id: int,
    db: Session = Depends(get_db),
    manager: User = Depends(get_current_manager)
):

    expense = db.query(ExpenseClaim).filter(
        ExpenseClaim.id == expense_id
    ).first()

    if not expense:
        raise HTTPException(404, "Expense not found")

    if expense.status != "Pending":
        raise HTTPException(400, "Expense is not pending")

    expense.status = "Rejected"
    expense.reviewed_by = manager.id

    db.commit()
    db.refresh(expense)

    expense_history.insert_one({
        "expense_id": expense.id,
        "employee_id": expense.employee_id,
        "action": "Expense Rejected",
        "rejected_by": manager.id,
        "amount": float(expense.amount),
        "status": "Rejected",
        "created_at": datetime.utcnow()
    })

    return {
        "message": "Expense rejected successfully",
        "expense_id": expense.id,
        "status": expense.status
    }


# =========================================
# 6. VIEW SINGLE EXPENSE
# =========================================

@router.get("/{expense_id}", response_model=ExpenseResponse)
def get_expense(
    expense_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):

    expense = db.query(ExpenseClaim).filter(
        ExpenseClaim.id == expense_id
    ).first()

    if not expense:
        raise HTTPException(404, "Expense not found")

    employee = db.query(Employee).filter(
        Employee.user_id == current_user.id
    ).first()

    if current_user.role.lower() != "manager":

        if not employee or expense.employee_id != employee.id:
            raise HTTPException(403, "You cannot view this expense")

    return expense