from car import Car
class NewCar(Car):
    def __init__(self,model,year,make,condation,mileage,transmission,fuel_type,price,vin,is_sold,warranty_info,delivery_date):
        super().__init__(model,year,make,condation,mileage,transmission,fuel_type,price,vin,is_sold)
        self.warranty_info = warranty_info
        self.delivery_date = delivery_date