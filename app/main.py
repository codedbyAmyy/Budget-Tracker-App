from fastapi import FastAPI
from app import models, database
from app.router import categories, users, transactions, recurring_bill, analytics, auth

models.Base.metadata.drop_all(bind=database.engine)
models.Base.metadata.create_all(bind=database.engine)

app = FastAPI(title="Personal Finance API")

app.include_router(users.router)
app.include_router(categories.router)
app.include_router(transactions.router)
app.include_router(recurring_bill.router)
app.include_router(analytics.router)
app.include_router(auth.router)

@app.get("/")
def read_root():
    return {"message": "Welcome to the Personal Finance API!"}