from fastapi import APIRouter, Depends, HTTPException
from fastapi.security import OAuth2PasswordRequestForm

from sqlalchemy.orm import Session
from app import models, schema, utils
from app.database import get_db

router = APIRouter(prefix="/auth", tags=["Authentication"])

@router.post("/login")
def login(user_credentials: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
    login_user = db.query(models.User).filter(models.User.email == user_credentials.username).first()
    if not login_user:
        raise HTTPException(status_code=400, detail="Invalid email or password")

    if not utils.verify_password(user_credentials.password, login_user.hashed_password):
        raise HTTPException(status_code=400, detail="Invalid email or password")

    access_token = utils.create_access_token(data={"user_id": login_user.id})
    return {"access_token": access_token, "token_type": "bearer"}