import logging

from fastapi import APIRouter, Depends, HTTPException
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.orm import Session
from app.services.auth import hash_password, verify_password, create_access_token, verify_token
from app.schemas import UserCreate, UserLogin, Token
from app.database import get_db
from app.models import User


logger = logging.getLogger("uvicorn")

router = APIRouter()

@router.post('/signup')
def signup(user:UserCreate,db=Depends(get_db)):
    print("SIGNUP ROUTE HIT", flush=True)
    logger.info("signup route called", extra={"username": user.username, "email": user.email})
    existing = db.query(User).filter(
        (User.username == user.username) | (User.email == user.email)
    ).first()
    if existing:
        logger.warning("signup failed - duplicate credentials", extra={"username": user.username, "email": user.email})
        raise HTTPException(
            status_code=400,
            detail="Username or Email already exists"
        )
    new_user = User(
        name=user.username,
        username=user.username,
        email=user.email,
        hashed_password=hash_password(user.password)
    )
    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    logger.info("signup success", extra={"user_id": new_user.id, "username": new_user.username})
    return {
        "message":"User created"
    }

@router.post('/login')
def login(user:UserLogin,db=Depends(get_db)):
    db_user = db.query(User).filter(User.username==user.username).first()
    if not db_user:
        raise HTTPException(
            status_code=404,
            detail="User does not exist"
        )

    if not verify_password(user.password,db_user.hashed_password):
        raise HTTPException(
            status_code=401,
            detail="Invalid Credential"
        )

    token = create_access_token({
        "sub":str(db_user.id)
    })
    return {
        "access_token":token,
        "token_type":"bearer"
    }