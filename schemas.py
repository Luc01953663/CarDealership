from datetime import datetime

from pydantic import BaseModel, ConfigDict, EmailStr, Field

from typing import Literal
from pydantic import BaseModel, Field


class CarCreate(BaseModel):
    make: str
    model: str
    year: int
    color: str | None = None
    mileage: int = Field(ge=0)
    condition: Literal["new", "used", "certified pre-owned"]
    transmission: Literal["automatic", "manual"]
    fuel_type: Literal["gas", "diesel", "electric", "hybrid"]
    price: float = Field(gt=0)
    vin: str = Field(min_length=17, max_length=17)


class CustomerCreate(BaseModel):
    name: str = Field(min_length=1)
    budget: float = Field(ge=0)
    preferred_make: str | None = None
    


class SalesRepCreate(BaseModel):
    name: str = Field(min_length=1)
    commission_rate: float = Field(ge=0, le=1)
    
class CreateTransaction(BaseModel):
    customer_id: int = Field(gt=0)
    sales_rep_id: int = Field(gt=0)
    price: float = Field(gt=0)
    
class ReceiptCar(BaseModel):
    vin: str
    year: int
    make: str
    model: str
    color: str | None = None


class ReceiptPerson(BaseModel):
    id: int
    name: str


class Receipt(BaseModel):
    receipt_id: int
    date: str
    car: ReceiptCar
    customer: ReceiptPerson
    sales_rep: ReceiptPerson
    listing_price: float
    sale_price: float
    commission: float