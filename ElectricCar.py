from car import Car

class Electric(Car):
    def __init__(self, model, year, make, color, condition, mileage, transmission,
                 fuel_type, price, vin, is_sold, battery_range, charging_type):
        super().__init__(model=model, year=year, make=make, color=color,
                         condition=condition, mileage=mileage,
                         transmission=transmission, fuel_type=fuel_type,
                         price=price, vin=vin, is_sold=is_sold)
        self.battery_range = battery_range
        self.charging_type = charging_type

    def extra_details(self):
        return (self.battery_range, self.charging_type)
        
        