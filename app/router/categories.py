from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app import models, schema
from app.database import get_db

router = APIRouter(prefix = "/categories", tags = ["categories"])

@router.post("/", response_model=schema.CategoryResponse)
def create_category(category: schema.CategoryCreate, db: Session = Depends(get_db)):
    db_category = models.Category(**category.model_dump())
    db.add(db_category)
    db.commit()
    db.refresh(db_category)
    return db_category  

@router.get("/", response_model=list[schema.CategoryResponse])
def get_categories(db: Session = Depends(get_db)):
 
    categories = db.query(models.Category).all()
    return categories

@router.put("/{category_id}", response_model=schema.CategoryResponse)
def update_category(category_id: int, updated_category: schema.CategoryBase, db: Session = Depends(get_db)):
    category_query = db.query(models.Category).filter(models.Category.id == category_id)
    category = category_query.first()

    if not category:
        raise HTTPException(status_code=404, detail="Category not found")

    category_query.update(updated_category.model_dump(), synchronize_session=False)
    db.commit()
    return category_query.first()


@router.delete("/{category_id}")
def delete_category(category_id: int, db: Session = Depends(get_db)):
    category = db.query(models.Category).filter(models.Category.id == category_id).first()
    
    if not category:
        raise HTTPException(status_code=404, detail="Category not found")
        
    db.delete(category)
    db.commit()
    return {"message": "Category deleted successfully"}
