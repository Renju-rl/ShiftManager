from jose import jwt, JWTError

from datetime import datetime, timedelta, timezone

from fastapi import Depends, HTTPException, status

from fastapi.security import OAuth2PasswordBearer

from sqlalchemy.orm import Session

from database import get_db

from models import User

from dotenv import load_dotenv

import os


load_dotenv()


SECRET_KEY = os.getenv("SECRET_KEY")

ALGORITHM = os.getenv("ALGORITHM", "HS256")

ACCESS_TOKEN_EXPIRE_MINUTES = int(
    os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", 60)
)


oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/auth/login")


# Create JWT token
def create_access_token(user_id):

    expire = datetime.now(timezone.utc) + timedelta(
        minutes=ACCESS_TOKEN_EXPIRE_MINUTES
    )

    data = {
        "sub": str(user_id),
        "exp": expire
    }

    token = jwt.encode(data, SECRET_KEY, algorithm=ALGORITHM)

    return token


# Get current logged-in user
def get_current_user(
    token: str = Depends(oauth2_scheme),
    db: Session = Depends(get_db)
):

    try:

        payload = jwt.decode(
            token,
            SECRET_KEY,
            algorithms=[ALGORITHM]
        )

        user_id = payload.get("sub")

        if user_id is None:
            raise HTTPException(status_code=401, detail="Invalid token")

    except JWTError:

        raise HTTPException(status_code=401, detail="Invalid token")

    user = db.query(User).filter(User.id == int(user_id)).first()

    if user is None or not user.is_active:

        raise HTTPException(
            status_code=401,
            detail="User not found or inactive"
        )

    return user


# Check manager permission
def get_current_manager(
    current_user: User = Depends(get_current_user)
):

    if current_user.role != "manager":

        raise HTTPException(
            status_code=403,
            detail="Manager permission required"
        )

    return current_user