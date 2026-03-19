"""
auth.py
JWT-based authentication + multi-tenant realtor management.
Each realtor has their own account, calendar config, and lead pool.
"""

import os
import uuid
from datetime import datetime, timedelta
from typing import Optional

from fastapi import Depends, HTTPException, Security
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from jose import JWTError, jwt
from passlib.context import CryptContext
from sqlalchemy.orm import Session
from sqlalchemy import Column, String, Boolean, DateTime, JSON
from pydantic import BaseModel

from database import Base, get_db

SECRET_KEY  = os.getenv("JWT_SECRET_KEY", "change-me-in-production")
ALGORITHM   = "HS256"
TOKEN_EXPIRE_MINUTES = 60 * 24  

pwd_context   = CryptContext(schemes=["bcrypt"], deprecated="auto")
bearer_scheme = HTTPBearer()



class RealtorDB(Base):
    __tablename__ = "realtors"
    id              = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    email           = Column(String, unique=True, index=True)
    hashed_password = Column(String)
    full_name       = Column(String)
    agency          = Column(String, nullable=True)
    is_active       = Column(Boolean, default=True)
    config          = Column(JSON, default=dict)  
    created_at      = Column(DateTime, default=datetime.utcnow)



class RealtorRegister(BaseModel):
    email:     str
    password:  str
    full_name: str
    agency:    Optional[str] = None


class RealtorLogin(BaseModel):
    email:    str
    password: str


class TokenResponse(BaseModel):
    access_token: str
    token_type:   str = "bearer"
    realtor_id:   str


class RealtorProfile(BaseModel):
    id:        str
    email:     str
    full_name: str
    agency:    Optional[str]
    config:    dict



def hash_password(password: str) -> str:
    return pwd_context.hash(password)


def verify_password(plain: str, hashed: str) -> bool:
    return pwd_context.verify(plain, hashed)


def create_access_token(realtor_id: str) -> str:
    expire  = datetime.utcnow() + timedelta(minutes=TOKEN_EXPIRE_MINUTES)
    payload = {"sub": realtor_id, "exp": expire}
    return jwt.encode(payload, SECRET_KEY, algorithm=ALGORITHM)


def decode_token(token: str) -> str:
    """Returns realtor_id from JWT or raises 401."""
    try:
        payload    = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        realtor_id = payload.get("sub")
        if not realtor_id:
            raise HTTPException(status_code=401, detail="Invalid token")
        return realtor_id
    except JWTError:
        raise HTTPException(status_code=401, detail="Invalid or expired token")



async def get_current_realtor(
    credentials: HTTPAuthorizationCredentials = Security(bearer_scheme),
    db: Session = Depends(get_db)
) -> RealtorDB:
    """Use as Depends() on any protected route."""
    realtor_id = decode_token(credentials.credentials)
    realtor    = db.query(RealtorDB).filter(RealtorDB.id == realtor_id).first()
    if not realtor or not realtor.is_active:
        raise HTTPException(status_code=401, detail="Realtor not found or inactive")
    return realtor



def register_realtor(data: RealtorRegister, db: Session) -> TokenResponse:
    existing = db.query(RealtorDB).filter(RealtorDB.email == data.email).first()
    if existing:
        raise HTTPException(status_code=400, detail="Email already registered")

    realtor = RealtorDB(
        id              = str(uuid.uuid4()),
        email           = data.email,
        hashed_password = hash_password(data.password),
        full_name       = data.full_name,
        agency          = data.agency,
        config          = {}
    )
    db.add(realtor)
    db.commit()
    db.refresh(realtor)

    return TokenResponse(
        access_token = create_access_token(realtor.id),
        realtor_id   = realtor.id
    )


def login_realtor(data: RealtorLogin, db: Session) -> TokenResponse:
    realtor = db.query(RealtorDB).filter(RealtorDB.email == data.email).first()
    if not realtor or not verify_password(data.password, realtor.hashed_password):
        raise HTTPException(status_code=401, detail="Invalid credentials")

    return TokenResponse(
        access_token = create_access_token(realtor.id),
        realtor_id   = realtor.id
    )


def update_realtor_config(realtor_id: str, config_updates: dict, db: Session) -> dict:
    """Update a realtor's config (calendar keys, Twilio number, etc.)"""
    realtor = db.query(RealtorDB).filter(RealtorDB.id == realtor_id).first()
    if not realtor:
        raise HTTPException(status_code=404, detail="Realtor not found")
    realtor.config = {**realtor.config, **config_updates}
    db.commit()
    return realtor.config