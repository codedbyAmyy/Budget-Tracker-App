from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import func

from app.database import get_db
from app import models, schema

router = APIRouter(prefix="/analytics", tags=["Analytics"])

@router.get("/{user_id}")
def get_analytics(user_id: int, db: Session = Depends(get_db)):
    total_expenses = db.query(func.sum(models.Transaction.amount)).filter(models.Transaction.user_id == user_id).scalar()

    spending_by_category = db.query(
        models.Transaction.category_id,
        func.sum(models.Transaction.amount)
    ).filter(
        models.Transaction.user_id == user_id
    ).group_by(
        models.Transaction.category_id
    ).all()

    # 1. Ensure total_balance isn't None (if the user has 0 transactions)
    safe_balance = total_expenses or 0.0

    # 2. Translate the raw SQLAlchemy rows into a clean list of dictionaries
    formatted_categories = []
    for row in spending_by_category:
        formatted_categories.append({
            "category_id": row[0],      # The first item in the tuple
            "total_amount": row[1]      # The second item (the sum)
        })

    return {
        "total_expenses": safe_balance,
        "spending_by_category": formatted_categories
    }