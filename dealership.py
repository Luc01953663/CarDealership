from database import insert_car, search_car, sold, sort_price, create_table, search_vin, insert_transaction, get_receipt
from customer import search_customer
from salesrep import search_sales
from datetime import date
class Dealership:
    def __init__(self):
        pass

    def add_car(self, make, model, year, color, mileage, condition,
                transmission, fuel_type, price, vin, is_sold):
        return insert_car(make, model, year, color, mileage, condition,
                          transmission, fuel_type, price, vin, is_sold)

    def search(self, model=None, make=None, year=None, minimum_price=None,
               maximum_price=None, condition=None, fuel_type=None,
               transmission=None):
        return search_car(model=model, make=make, year=year,
                          minimum_price=minimum_price,
                          maximum_price=maximum_price, condition=condition,
                          fuel_type=fuel_type, transmission=transmission)

    def create_tables(self):
        create_table()

    def is_sold(self,vin):
        sold(vin)
        
    def sort(self,num):
        sort_price(num)
    
    def find_vin(vin):
        search_vin(vin)
    
    def transaction_insert(self,cars_id,customer_id,sale_id,price,commission_amount,date):
        return insert_transaction(cars_id,customer_id,sale_id,price,commission_amount,date)
          

    def date(self):
        Date = date.today()
        return Date.isoformat() 
    
    
    def receipt(self, transaction_id):
        row = get_receipt(transaction_id)
        if row is None:
            return None
        return {
            "receipt_id": row["receipt_id"],
            "date": row["date"],
            "car": {
                "vin": row["vin"],
                "year": row["year"],
                "make": row["make"],
                "model": row["model"],
                "color": row["color"],
            },
            "customer": {"id": row["customer_id"], "name": row["customer_name"]},
            "sales_rep": {"id": row["sales_rep_id"], "name": row["sales_rep_name"]},
            "listing_price": row["listing_price"],
            "sale_price": row["sale_price"],
            "commission": row["commission"],
        }
    
    def sell(self,cus_id,sale_id,vin,customer_price):
        vins = search_vin(vin)
        cus_ids = search_customer(cus_id)
        sale_ids = search_sales(sale_id)
        
        if vins is None:
            print("the vin doesnt exist")
            return None
        elif cus_ids is None:
            print("The customer doesn't exist")
            return None
        elif sale_ids is None:
            print("the sales id person doesn't exist")
            return None
        elif vins["is_sold"] == 1:
            print("the car is already sold")
            return None
        final_price = vins["price"] - customer_price
        commission = round(final_price * sale_ids["commission_rate"], 2)
        car_id = vins["id"]
        customer_id = cus_ids["id"]
        sale_rep_id = sale_ids["id"]
        transaction_id = insert_transaction(car_id,customer_id,sale_rep_id,final_price,commission,self.date())
        if transaction_id is None:
            return None
        sold(vin)
        return transaction_id