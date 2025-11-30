from pydantic import BaseModel
from typing import List, Optional
from datetime import datetime


class OperatorBase(BaseModel):
    name: str
    is_active: bool = True
    max_leads: int = 10


class OperatorCreate(OperatorBase):
    pass


class Operator(OperatorBase):
    id: int
    current_load: int = 0

    class Config:
        orm_mode = True


class SourceBase(BaseModel):
    name: str
    description: Optional[str] = None


class SourceCreate(SourceBase):
    pass


class Source(SourceBase):
    id: int

    class Config:
        orm_mode = True


class OperatorSourceWeightBase(BaseModel):
    operator_id: int
    source_id: int
    weight: int = 1


class OperatorSourceWeightCreate(OperatorSourceWeightBase):
    pass


class OperatorSourceWeight(OperatorSourceWeightBase):
    id: int

    class Config:
        orm_mode = True


class LeadBase(BaseModel):
    external_id: Optional[str] = None
    phone: Optional[str] = None
    email: Optional[str] = None


class LeadCreate(LeadBase):
    pass


class Lead(LeadBase):
    id: int
    created_at: datetime

    class Config:
        orm_mode = True


class ContactBase(BaseModel):
    source_id: int
    message: Optional[str] = None
    external_id: Optional[str] = None
    phone: Optional[str] = None
    email: Optional[str] = None


class ContactCreate(ContactBase):
    pass


class Contact(ContactBase):
    id: int
    lead_id: int
    operator_id: Optional[int]
    status: str
    created_at: datetime

    class Config:
        orm_mode = True


class DistributionResult(BaseModel):
    contact: Contact
    assigned_operator: Optional[Operator] = None
    success: bool
    message: str
