from database import insert_sales_rep, search_sales

class Sales_rep():
    def __init__(self,name,commission_rate):
        self.name = name
        self.commission_rate = commission_rate
    
    def sales_insert(name,commisson_rate):
        insert_sales_rep(name,commisson_rate)
    def search_sales_rep(sales_id):
        search_sales(sales_id)