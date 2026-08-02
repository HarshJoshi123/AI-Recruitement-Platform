from fastapi import Depends, HTTPException
from datetime import datetime, timedelta
from sqlalchemy.orm import Session
from jose import jwt, JWTError
from passlib.context import CryptContext
from fastapi.security import OAuth2PasswordBearer
from app.database import get_db
from app.models import User
import os

# Load auth-related secrets from environment variables. Set defaults where appropriate.
SECRET_KEY = os.environ.get("SECRET_KEY", "change-me-please")
ALGORITHM = os.environ.get("ALGORITHM", "HS256")
ACCESS_TOKEN_EXPIRE_MINUTES = int(os.environ.get("ACCESS_TOKEN_EXPIRE_MINUTES", "2880"))

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/login")

pwd_context= CryptContext(
    schemes=["bcrypt"],
    deprecated="auto"
)

def hash_password(password:str):
    return pwd_context.hash(password)

def verify_password(plain_pass,hashed_pass):
    return pwd_context.verify(plain_pass,hashed_pass)

def create_access_token(data:dict):
    payload=data.copy()
    expire = datetime.now()+timedelta(
        minutes=ACCESS_TOKEN_EXPIRE_MINUTES
    )
    payload["exp"] = expire
    return jwt.encode(
        payload,SECRET_KEY,ALGORITHM
    )

def verify_token(token:str):
    try:
        payload = jwt.decode(
            token,SECRET_KEY,algorithms=[ALGORITHM]
        )
        return payload
    except JWTError:
        return None


def get_current_user(token=Depends(oauth2_scheme),db:Session = Depends(get_db)):
    payload = verify_token(token)
    if payload is None:
        raise HTTPException(
            status_code = 401,
            detail="Invalid or Expired token"
        )
    user_id = payload.get("sub") # sub has user id
    if user_id is None:
        raise HTTPException(
             status_code=404,
             detail="No User id found"
        )
    user = db.query(User).filter(User.id == int(user_id)).first()

    if user is None:
        raise HTTPException(
            status_code=404,
            detail="User not found"
        )

    return user
    
