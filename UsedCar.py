from car import Car 

class UsedCar(Car):
    def __init__(self, model, year, make, condation, mileage, transmission, fuel_type, price, vin, is_sold,previous_owners,accident_history,inspection_report):
        super().__init__(model, year, make, condation, mileage, transmission, fuel_type, price, vin, is_sold)
        self.previous_owners = previous_owners
        self.accident_history = accident_history
        self.inspection_report = inspection_report
        
        