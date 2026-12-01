from database import search_customer,insert_customer

class customer():
    def __init__(self,name,budget,preferred_make):
        self.name = name
        self.budget = budget
        self.preferred_make = preferred_make
        
    def search_id(id):
        search_customer(id)
    
    def add_customer(name,budget,preferred_make):
        insert_customer(name,budget,preferred_make)