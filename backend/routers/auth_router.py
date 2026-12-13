from fastapi import APIRouter, Depends, HTTPException

from sqlalchemy.orm import Session

from pydantic import BaseModel, EmailStr

from fastapi.security import OAuth2PasswordRequestForm

from database import get_db

from models import User

from schemas import UserResponse

from utils.checking_password import hash_password, verify_password

from utils.token import create_access_token


router = APIRouter(
    prefix="/auth",
    tags=["Authentication"]
)


# Registration input
class RegisterSchema(BaseModel):

    username: str

    email: EmailStr

    password: str


# ==================================
# REGISTER
# ==================================

@router.post("/register")

def register_user(
    user: RegisterSchema,
    db: Session = Depends(get_db)
):

    # Check existing email
    existing_user = db.query(User).filter(
        User.email == user.email
    ).first()

    if existing_user:

        raise HTTPException(
            status_code=400,
            detail="Email already registered"
        )

    # Hash password
    hashed_password = hash_password(user.password)

    # Create user
    new_user = User(
        username=user.username,
        email=user.email,
        hashed_password=hashed_password,
        role="employee"
    )

    db.add(new_user)

    db.commit()

    db.refresh(new_user)

    return {
        "message": "Registration successful",
        "user_id": new_user.id
    }


# ==================================
# LOGIN
# ==================================

@router.post("/login")

def login_user(
    form_data: OAuth2PasswordRequestForm = Depends(),
    db: Session = Depends(get_db)
):

    # Find user using email
    user = db.query(User).filter(
        User.email == form_data.username
    ).first()

    if not user:

        raise HTTPException(
            status_code=401,
            detail="Invalid email or password"
        )

    # Verify password
    if not verify_password(
        form_data.password,
        user.hashed_password
    ):

        raise HTTPException(
            status_code=401,
            detail="Invalid email or password"
        )

    if not user.is_active:

        raise HTTPException(
            status_code=403,
            detail="Account is inactive"
        )

    # Generate token
    access_token = create_access_token(user.id)

    return {
        "message": "Login successful",
        "access_token": access_token,
        "token_type": "bearer",
        "user_id": user.id,
        "role": user.role
    }