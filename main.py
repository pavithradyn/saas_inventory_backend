from fastapi import FastAPI, HTTPException, Depends
from sqlalchemy.orm import Session
from database import engine, SessionLocal, Base
from models import Tenant, Inventory, Expense

# Create all tables if they don't exist
Base.metadata.create_all(bind=engine)

app = FastAPI(title="Multi-Tenant SaaS Inventory & Expense Management")

# -------------------
# DB Session dependency
# -------------------
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# -------------------
# Tenants API
# -------------------
@app.post("/tenants/")
def create_tenant(name: str, db: Session = Depends(get_db)):
    new_tenant = Tenant(name=name)
    db.add(new_tenant)
    db.commit()
    db.refresh(new_tenant)
    return {"id": new_tenant.id, "name": new_tenant.name}

@app.get("/tenants/")
def list_tenants(db: Session = Depends(get_db)):
    tenants = db.query(Tenant).all()
    return [{"id": t.id, "name": t.name} for t in tenants]

# -------------------
# Inventory API
# -------------------
@app.post("/inventory/")
def add_inventory(product_name: str, quantity: int, price: float, tenant_id: int, db: Session = Depends(get_db)):
    tenant = db.query(Tenant).filter(Tenant.id == tenant_id).first()
    if not tenant:
        raise HTTPException(status_code=404, detail="Tenant not found")
    new_item = Inventory(
        tenant_id=tenant_id,
        product_name=product_name,
        quantity=quantity,
        price=price
    )
    db.add(new_item)
    db.commit()
    db.refresh(new_item)
    return {
        "id": new_item.id,
        "tenant_id": new_item.tenant_id,
        "product_name": new_item.product_name,
        "quantity": new_item.quantity,
        "price": float(new_item.price)
    }

@app.get("/inventory/")
def list_inventory(tenant_id: int, db: Session = Depends(get_db)):
    items = db.query(Inventory).filter(Inventory.tenant_id == tenant_id).all()
    return [
        {
            "id": item.id,
            "product_name": item.product_name,
            "quantity": item.quantity,
            "price": float(item.price)
        } for item in items
    ]

# -------------------
# Expenses API
# -------------------
@app.post("/expenses/")
def add_expense(tenant_id: int, description: str, amount: float, db: Session = Depends(get_db)):
    tenant = db.query(Tenant).filter(Tenant.id == tenant_id).first()
    if not tenant:
        raise HTTPException(status_code=404, detail="Tenant not found")
    new_expense = Expense(
        tenant_id=tenant_id,
        description=description,
        amount=amount
    )
    db.add(new_expense)
    db.commit()
    db.refresh(new_expense)
    return {
        "id": new_expense.id,
        "tenant_id": new_expense.tenant_id,
        "description": new_expense.description,
        "amount": float(new_expense.amount)
    }

@app.get("/expenses/")
def list_expenses(tenant_id: int, db: Session = Depends(get_db)):
    expenses = db.query(Expense).filter(Expense.tenant_id == tenant_id).all()
    return [
        {
            "id": e.id,
            "description": e.description,
            "amount": float(e.amount),
            "expense_date": e.expense_date
        } for e in expenses
    ]
