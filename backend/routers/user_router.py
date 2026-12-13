from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from database import get_db
from models import User
from schemas import UserResponse, UserUpdate

from utils.token import get_current_user, get_current_manager


router = APIRouter(
    prefix="/users",
    tags=["User Management"]
)


# =========================================
# 1. GET LOGGED-IN USER PROFILE
# =========================================

@router.get("/me", response_model=UserResponse)
def get_my_profile(
    current_user: User = Depends(get_current_user)
):

    return current_user


# =========================================
# 2. UPDATE OWN PROFILE
# =========================================

@router.put("/me", response_model=UserResponse)
def update_my_profile(
    user_data: UserUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):

    update_data = user_data.model_dump(exclude_unset=True)

    # Employees cannot change their own role
    update_data.pop("role", None)

    if not update_data:
        raise HTTPException(
            status_code=400,
            detail="No valid profile details provided"
        )

    # Check username
    if "username" in update_data:

        existing_username = db.query(User).filter(
            User.username == update_data["username"],
            User.id != current_user.id
        ).first()

        if existing_username:
            raise HTTPException(
                status_code=400,
                detail="Username already exists"
            )

    # Check email
    if "email" in update_data:

        existing_email = db.query(User).filter(
            User.email == update_data["email"],
            User.id != current_user.id
        ).first()

        if existing_email:
            raise HTTPException(
                status_code=400,
                detail="Email already exists"
            )

    # Update profile
    for key, value in update_data.items():
        setattr(current_user, key, value)

    db.commit()
    db.refresh(current_user)

    return current_user


# =========================================
# 3. MANAGER VIEW ALL USERS
# =========================================

@router.get("/", response_model=list[UserResponse])
def get_all_users(
    db: Session = Depends(get_db),
    manager: User = Depends(get_current_manager)
):

    users = db.query(User).order_by(
        User.id.desc()
    ).all()

    return users


# =========================================
# 4. MANAGER VIEW SINGLE USER
# =========================================

@router.get("/{user_id}", response_model=UserResponse)
def get_user(
    user_id: int,
    db: Session = Depends(get_db),
    manager: User = Depends(get_current_manager)
):

    user = db.query(User).filter(
        User.id == user_id
    ).first()

    if not user:
        raise HTTPException(
            status_code=404,
            detail="User not found"
        )

    return user


# =========================================
# 5. MANAGER UPDATE USER
# =========================================

@router.put("/{user_id}", response_model=UserResponse)
def update_user(
    user_id: int,
    user_data: UserUpdate,
    db: Session = Depends(get_db),
    manager: User = Depends(get_current_manager)
):

    user = db.query(User).filter(
        User.id == user_id
    ).first()

    if not user:
        raise HTTPException(
            status_code=404,
            detail="User not found"
        )

    update_data = user_data.model_dump(exclude_unset=True)

    if not update_data:
        raise HTTPException(
            status_code=400,
            detail="No update information provided"
        )

    # Prevent changing own manager role
    if user.id == manager.id and "role" in update_data:
        raise HTTPException(
            status_code=400,
            detail="You cannot change your own role"
        )

    # Validate role
    if "role" in update_data:

        if update_data["role"] not in ["manager", "employee"]:
            raise HTTPException(
                status_code=400,
                detail="Invalid role"
            )

    # Check username
    if "username" in update_data:

        existing_username = db.query(User).filter(
            User.username == update_data["username"],
            User.id != user_id
        ).first()

        if existing_username:
            raise HTTPException(
                status_code=400,
                detail="Username already exists"
            )

    # Check email
    if "email" in update_data:

        existing_email = db.query(User).filter(
            User.email == update_data["email"],
            User.id != user_id
        ).first()

        if existing_email:
            raise HTTPException(
                status_code=400,
                detail="Email already exists"
            )

    # Update user
    for key, value in update_data.items():
        setattr(user, key, value)

    db.commit()
    db.refresh(user)

    return user


# =========================================
# 6. MANAGER DEACTIVATE USER
# =========================================

@router.delete("/{user_id}")
def deactivate_user(
    user_id: int,
    db: Session = Depends(get_db),
    manager: User = Depends(get_current_manager)
):

    user = db.query(User).filter(
        User.id == user_id
    ).first()

    if not user:
        raise HTTPException(
            status_code=404,
            detail="User not found"
        )

    if user.id == manager.id:
        raise HTTPException(
            status_code=400,
            detail="You cannot deactivate your own account"
        )

    if not user.is_active:
        raise HTTPException(
            status_code=400,
            detail="User is already inactive"
        )

    # Soft delete
    user.is_active = False

    db.commit()

    return {
        "message": "User deactivated successfully",
        "user_id": user.id,
        "is_active": user.is_active
    }
