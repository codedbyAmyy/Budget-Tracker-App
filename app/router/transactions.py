from fastapi import APIRouter, Depends, HTTPException, UploadFile, File
from fastapi.responses import StreamingResponse

from sqlalchemy.orm import Session
from app import models
from app.database import get_db

import csv
import io
from datetime import datetime

router = APIRouter(prefix="/transactions",tags=["Transactions"])

@router.post("/upload/")
def upload_csv(
    user_id: int, 
    file: UploadFile = File(...), 
    db: Session = Depends(get_db)
):   
    if not file.filename.endswith('.csv'):
        raise HTTPException(status_code=400, detail="Only CSV files are allowed.")
    
    try:
        contents = file.file.read()
        decoded_content = contents.decode('utf-8')
        
        csv_reader = csv.DictReader(io.StringIO(decoded_content))
        
        transactions_to_save = []
        
        for row in csv_reader:
            parsed_date = datetime.strptime(row['date'], '%Y-%m-%d').date()
            
            new_transaction = models.Transaction(
                user_id=user_id,
                category_id=int(row['category_id']) if row.get('category_id') else None,
                amount=float(row['amount']),
                transaction_date=parsed_date,
                description=row.get('description', '')
            )
            transactions_to_save.append(new_transaction)
            
        db.add_all(transactions_to_save)
        db.commit()
        
        return {
            "filename": file.filename,
            "transactions_imported": len(transactions_to_save),
            "message": "CSV imported successfully!"
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"There was an error processing the CSV: {str(e)}")
    
    finally:
        file.file.close()

@router.get("/export/{user_id}")
def export_csv(user_id: int, db: Session = Depends(get_db)):
    transactions = db.query(models.Transaction).filter(models.Transaction.user_id == user_id).all()

    if not transactions:
        raise HTTPException(status_code=404, detail="No transactions found for this user.")

    output = io. StringIO()

    writer = csv.writer(output)
    writer.writerow(['id', 'user_id', 'category_id', 'amount', 'transaction_date', 'description'])

    for transaction in transactions:
        writer.writerow([
            transaction.id,
            transaction.user_id,
            transaction.category_id,
            transaction.amount,
            transaction.transaction_date,
            transaction.description
        ])

    output.seek(0)

    return StreamingResponse(
        output,
        media_type="text/csv",
        headers={"Content-Disposition": f"attachment; filename=transactions_user_{user_id}.csv"}
    )   

