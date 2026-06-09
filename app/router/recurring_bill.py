from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from typing import List
from datetime import timedelta, date

from app import models, schema
from app.database import get_db

router = APIRouter(prefix="/recurring-bills", tags=["Recurring Bills"])

@router.post("/", response_model=schema.RecurringBillResponse, status_code=201)
def create_recurring_bill(bill: schema.RecurringBillCreate, db: Session = Depends(get_db)):
    check_user = db.query(models.User).filter(models.User.id == bill.user_id).first()
    if not check_user:
        raise HTTPException(status_code=404, detail="User not found")
    
    new_bill = models.RecurringBill(**bill.model_dump())
    db.add(new_bill)
    db.commit()
    db.refresh(new_bill)
    return new_bill

@router.get("/{bill_id}", response_model=List[schema.RecurringBillResponse])
def get_recurring_bill(user_id: int, db: Session = Depends(get_db)):
    bill = db.query(models.RecurringBill).filter(models.RecurringBill.id == user_id).all()
    if not bill:
        raise HTTPException(status_code=404, detail="Recurring bill not found")
    return bill

@router.put("/{bill_id}", response_model=(schema.RecurringBillResponse))
def update_recurring_bill(bill_id: int, updated_bill: schema.RecurringBillBase, db: Session = Depends(get_db)):
    bill_query = db.query(models.RecurringBill).filter(models.RecurringBill.id == bill_id)
    bill = bill_query.first()

    if not bill:
        raise HTTPException(status_code=404, detail="Recurring bill not found")
    bill_query.update(updated_bill.model_dump())
    db.commit()
    db.refresh(bill)
    return bill_query.first()

@router.delete("/{bill_id}")
def delete_recurring_bill(bill_id: int, db: Session = Depends(get_db)):
    delete_query = db.query(models.RecurringBill).filter(models.RecurringBill.id == bill_id).first()
    if delete_query is None:
        raise HTTPException(status_code=404, detail="Recurring bill not found")
    db.delete(delete_query)
    db.commit()
    return {"detail": "Recurring bill deleted"}

@router.post("/process")
def process_bills(db: Session = Depends(get_db)):
    process_query = db.query(models.RecurringBill).filter(
        models.RecurringBill.is_active == True, 
        models.RecurringBill.next_due_date <= date.today()
        ).all()

    if not process_query:
        raise HTTPException(status_code=404, detail="No recurring bills to process")
    else:
        for bill in process_query:
            new_transaction = models.Transaction(
                user_id = bill.user_id,
                category_id = bill.category_id,
                amount = -bill.amount, # make this a negative value because you want to treat recurring bills as expenses
                transaction_date = date.today(),
                description = "Auto-payment: " + bill.description
            )
            db.add(new_transaction)
            bill.next_due_date += timedelta(days=30)
        db.commit()
        return {"detail": f"Processed {len(process_query)} recurring bills"}
    
