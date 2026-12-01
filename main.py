import uvicorn
from fastapi import FastAPI,status,HTTPException
from dealership import Dealership
from salesrep import insert_sales_rep
from customer import search_customer,insert_customer
from schemas import CarCreate,CreateTransaction,CustomerCreate,SalesRepCreate, Receipt, ReceiptCar, ReceiptPerson


app = FastAPI()

dealer = Dealership()
dealer.create_tables()      # safe to run every start, because of IF NOT EXISTS


@app.get("/", name="home")
def home():
    return {"message": "hello world"}

@app.get("/car", name = "get_cars", status_code=200)
def get_car(model: str | None = None,
    make: str | None = None,
    year: int | None = None,
    minimum_price: float | None = None,
    maximum_price: float | None = None,
    condition: str | None = None,
    fuel_type: str | None = None,
    transmission: str | None = None
    ):
    rows = dealer.search(
        model=model,
        make=make,
        year=year,
        minimum_price=minimum_price,
        maximum_price=maximum_price,
        condition=condition,
        fuel_type=fuel_type,
        transmission=transmission,
    )
    
    
    return [dict(row) for row in rows]


@app.get("/customers/{customer_id}")
def get_customer(customer_id:int):
    rows = search_customer(customer_id)
    
    if rows is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail= "The customer id doesnt exist"
        )
    return dict(rows)


@app.post("/cars", status_code=status.HTTP_201_CREATED, name="create_car")
def create_car(car: CarCreate):
    new_id = dealer.add_car(
        make=car.make,
        model=car.model,
        year=car.year,
        color=car.color,
        mileage=car.mileage,
        condition=car.condition,
        transmission=car.transmission,
        fuel_type=car.fuel_type,
        price=car.price,
        vin=car.vin,
        is_sold=0,
    )
    if new_id is None:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Car was not added: the VIN already exists or a value was rejected.",
        )
    return {"id": new_id}
    
@app.get("/vin/{vin}")
def search_v(vin:str):
    row = dealer.find_vin(vin)
    if row is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail= "The vin doesnt exist"
            )
    return dict(row)
    
    
@app.post("/customer", status_code=status.HTTP_201_CREATED, name="customer_create")
def create_customer(customer:CustomerCreate):
    rows = insert_customer(name = customer.name,budget = customer.budget,preferred_make = customer.preferred_make)
    
    if rows is None:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="We couldn't create your account"
        )
    return {"id":rows}
    
@app.post("/sales_rep",status_code=status.HTTP_201_CREATED, name="sales_rep")
def create_sale(sales:SalesRepCreate):
    rep_id = insert_sales_rep(name = sales.name,commission_rate = sales.commission_rate)
    
    if rep_id is None:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="We couldn't create your account"
            )
    return {"id":rep_id}
        
@app.get("/receipt/{receipt_id}")
def get_receipt(receipt_id: int):
    rows = dealer.receipt(receipt_id)
    if rows is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Receipt not found"
        )
    return rows

@app.post("/transaction/{vin}", status_code=status.HTTP_201_CREATED)
def create_transaction(trans: CreateTransaction, vin: str):
    rows = dealer.sell(cus_id=trans.customer_id, sale_id=trans.sales_rep_id, vin=vin, customer_price=trans.price)
    if rows is None:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="The transaction couldn't go through"
        )
    return {"id": rows}


if __name__ == "__main__":
    uvicorn.run("main:app", host="127.0.0.1", port=8000, reload=True)