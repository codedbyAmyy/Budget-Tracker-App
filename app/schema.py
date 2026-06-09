from pydantic import BaseModel
from datetime import datetime

# USER SCHEMA
class UserBase(BaseModel):
    email: str

class UserCreate(UserBase):
    password: str

class UserResponse(UserBase):
    id: int
    created_at: datetime

    model_config = {"from_attributes": True}

# CATEGORY SCHEMA
class CategoryBase(BaseModel):
    name: str
    is_custom: bool

class CategoryCreate(CategoryBase):
    user_id: int

class CategoryResponse(CategoryBase):
    id: int
    user_id: int
    created_at: datetime | None = None
    model_config = {"from_attributes": True}

# TRANSACTION SCHEMA
class TransactionBase(BaseModel):
    amount: float
    transaction_date: datetime
    description: str | None = None
    category_id: int

class TransactionCreate(TransactionBase):
    user_id: int

class TransactionResponse(TransactionBase):
    id: int
    user_id: int
    created_at: datetime | None = None
    model_config = {"from_attributes": True}

# RECURRING BILL SCHEMA
class RecurringBillBase(BaseModel):
    amount: float
    description: str
    frequency: str
    next_due_date: datetime
    is_active: bool = True

class RecurringBillCreate(RecurringBillBase):
    user_id: int
    category_id: int

class RecurringBillResponse(RecurringBillBase):
    id: int
    user_id: int
    category_id: int
    created_at: datetime | None = None
    model_config = {"from_attributes": True}