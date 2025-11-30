from fastapi import FastAPI, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List

import models
from database import engine, get_db
from schemas import (
    Operator, OperatorCreate, Source, SourceCreate,
    Contact, ContactCreate, OperatorSourceWeight, OperatorSourceWeightCreate,
    Lead, DistributionResult
)
from services import DistributionService

models.Base.metadata.create_all(bind=engine)

app = FastAPI(title="Mini CRM Distribution System")


# Operators CRUD
@app.post("/operators/", response_model=Operator)
def create_operator(operator: OperatorCreate, db: Session = Depends(get_db)):
    db_operator = models.Operator(**operator.dict())
    db.add(db_operator)
    db.commit()
    db.refresh(db_operator)
    return db_operator


@app.get("/operators/", response_model=List[Operator])
def read_operators(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    operators = db.query(models.Operator).offset(skip).limit(limit).all()

    # Добавляем текущую нагрузку
    for operator in operators:
        current_load = db.query(models.Contact).filter(
            models.Contact.operator_id == operator.id,
            models.Contact.status.in_(["new", "in_progress"])
        ).count()
        operator.current_load = current_load

    return operators


# Sources CRUD
@app.post("/sources/", response_model=Source)
def create_source(source: SourceCreate, db: Session = Depends(get_db)):
    db_source = models.Source(**source.dict())
    db.add(db_source)
    db.commit()
    db.refresh(db_source)
    return db_source


@app.get("/sources/", response_model=List[Source])
def read_sources(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    return db.query(models.Source).offset(skip).limit(limit).all()


# Operator-Source Weights
@app.post("/operator-weights/", response_model=OperatorSourceWeight)
def create_operator_weight(weight: OperatorSourceWeightCreate, db: Session = Depends(get_db)):
    db_weight = models.OperatorSourceWeight(**weight.dict())
    db.add(db_weight)
    db.commit()
    db.refresh(db_weight)
    return db_weight


# Contacts Distribution
@app.post("/contacts/", response_model=DistributionResult)
def create_contact(contact: ContactCreate, db: Session = Depends(get_db)):
    distribution_service = DistributionService(db)
    result = distribution_service.distribute_contact(contact)
    return result


# Leads
@app.get("/leads/", response_model=List[Lead])
def read_leads(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    return db.query(models.Lead).offset(skip).limit(limit).all()


# Contacts
@app.get("/contacts/", response_model=List[Contact])
def read_contacts(skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    return db.query(models.Contact).offset(skip).limit(limit).all()


@app.get("/")
def read_root():
    return {"message": "Mini CRM Distribution System"}


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="0.0.0.0", port=8000)
