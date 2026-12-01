import sqlite3

def get_connections():
   conn = sqlite3.connect("dealership.db")
   conn.execute("PRAGMA foreign_keys = ON")
   conn.row_factory = sqlite3.Row
   return conn

def create_cars(c):
    c.execute("""
        CREATE TABLE IF NOT EXISTS cars (
            "id" INTEGER,
            "make" TEXT NOT NULL,
            "model" TEXT NOT NULL,
            "year" INTEGER NOT NULL,
            "color" TEXT,
            "mileage" INTEGER NOT NULL CHECK("mileage" >= 0),
            "condition" TEXT NOT NULL CHECK("condition" IN ('new', 'used', 'certified pre-owned')),
            "transmission" TEXT NOT NULL CHECK("transmission" IN ('automatic', 'manual')),
            "fuel_type" TEXT NOT NULL CHECK("fuel_type" IN ('gas', 'diesel', 'electric', 'hybrid')),
            "price" NUMERIC NOT NULL CHECK("price" > 0),
            "vin" TEXT NOT NULL UNIQUE,
            "is_sold" INTEGER NOT NULL DEFAULT 0 CHECK("is_sold" IN (0, 1)),
            PRIMARY KEY("id")
        )
    """)

def create_customer(c):
    c.execute("""
        CREATE TABLE IF NOT EXISTS customers (
            "id" INTEGER,
            "name" TEXT NOT NULL,
            "budget" NUMERIC NOT NULL CHECK("budget" >= 0),
            "preferred_make" TEXT,
            PRIMARY KEY("id")
        )
    """)

def create_sales_reps(c):
    c.execute("""
        CREATE TABLE IF NOT EXISTS sales_reps (
            "id" INTEGER,
            "name" TEXT NOT NULL,
            "commission_rate" NUMERIC NOT NULL CHECK("commission_rate" >= 0 AND "commission_rate" <= 1),
            PRIMARY KEY("id")
        )
    """)

def create_transactions(c):
    c.execute("""
        CREATE TABLE IF NOT EXISTS transactions (
            "id" INTEGER,
            "car_id" INTEGER NOT NULL UNIQUE,
            "customer_id" INTEGER NOT NULL,
            "sales_rep_id" INTEGER NOT NULL,
            "price" NUMERIC NOT NULL CHECK("price" > 0),
            "commission_amount" NUMERIC NOT NULL CHECK("commission_amount" >= 0),
            "date" TEXT NOT NULL,
            PRIMARY KEY("id"),
            FOREIGN KEY("car_id") REFERENCES "cars"("id") ON DELETE RESTRICT,
            FOREIGN KEY("customer_id") REFERENCES "customers"("id") ON DELETE RESTRICT,
            FOREIGN KEY("sales_rep_id") REFERENCES "sales_reps"("id") ON DELETE RESTRICT
        )
    """)
    
def create_table():
    conn = get_connections()
    c = conn.cursor()
    try:
        create_cars(c)
        create_sales_reps(c)
        create_customer(c)
        create_transactions(c)
        accidents(c)
        electric_car_details(c)
        used_car_details(c)
        new_car_details(c)
        conn.commit()   
    finally:
        conn.close()   
    

def insert_car(make, model, year, color, mileage, condition,
               transmission, fuel_type, price, vin, is_sold):
    conn = get_connections()
    cursor = conn.cursor()
    try:
        cursor.execute("""
            INSERT INTO cars (make, model, year, color, mileage, condition,
                              transmission, fuel_type, price, vin, is_sold)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (make, model, year, color, mileage, condition,
              transmission, fuel_type, price, vin, is_sold))
        conn.commit()
        return cursor.lastrowid      # the new car's id
    except sqlite3.IntegrityError as error:
        print(error)
        conn.rollback()
        return None                  # signals "not saved" to the caller
    finally:
        conn.close()

def insert_transaction(cars_id,customer_id,sale_id,price,commission_amount,date):
    conn = get_connections()
    cursor = conn.cursor()
    try:
        cursor.execute("""
            INSERT INTO transactions(car_id,customer_id,sales_rep_id,price,commission_amount,date)
            VALUES(?,?,?,?,?,?)
                       """, (cars_id,customer_id,sale_id,price,commission_amount,date))
        conn.commit()
        return cursor.lastrowid
    except sqlite3.IntegrityError as error:
        print(error)
        conn.rollback()
        return None
    finally:
        conn.close()
     
def search_car(model=None, make=None, year=None, minimum_price=None,
               maximum_price=None, condition=None, fuel_type=None,
               transmission=None):
    con = ["is_sold = 0"]
    values = []
    conn = get_connections()
    c = conn.cursor()
    try:
        if model is not None:
            con.append("model = ?")
            values.append(model)
        if make is not None:
            con.append("make = ?")
            values.append(make)
        if year is not None:
            con.append("year = ?")
            values.append(year)
        if minimum_price is not None:
            con.append("price >= ?")
            values.append(minimum_price)
        if maximum_price is not None:
            con.append("price <= ?")
            values.append(maximum_price)
        if condition is not None:
            con.append("condition = ?")
            values.append(condition)
        if fuel_type is not None:
            con.append("fuel_type = ?")
            values.append(fuel_type)
        if transmission is not None:
            con.append("transmission = ?")
            values.append(transmission)

        query = "SELECT * FROM cars WHERE " + " AND ".join(con)
        c.execute(query, values)
        rows = c.fetchall()
        return rows
    finally:
        conn.close()
    
def sort_price(order): # use if statement
    conn = get_connections()
    conn.row_factory = sqlite3.Row
    c = conn.cursor()
    try:
        if order == "1":
            c.execute("SELECT * FROM cars WHERE is_sold = 0 ORDER BY price DESC")
        elif order == "2":
            c.execute("SELECT * FROM cars WHERE is_sold = 0 ORDER BY price ASC")
        else:
            raise ValueError("order must be 1 or 2")
        rows = c.fetchall()
        return rows
    finally:
        conn.close()
            
            
def sold(vin):
    conn = get_connections()
    c = conn.cursor()
    sold = 1
    try:
        c.execute("UPDATE cars SET is_sold = ? WHERE vin = ?",(sold,vin))
        conn.commit()
        return c.rowcount   
    except sqlite3.IntegrityError as error:
        print(error)
        conn.rollback()
        return None
    finally:
        conn.close()
        
def new_car_details(c):
    c.execute("""
        CREATE TABLE IF NOT EXISTS new_car (
            "id" INTEGER,
            "car_id" INTEGER,
            "warranty_info" TEXT,
            "delivery_date" TEXT,
            PRIMARY KEY("id"),
            FOREIGN KEY("car_id") REFERENCES "cars"("id") ON DELETE RESTRICT
        )
    """)

def used_car_details(c):
    c.execute("""
        CREATE TABLE IF NOT EXISTS used_car (
            "id" INTEGER,
            "car_id" INTEGER,
            "previous_owners" INTEGER,
            "inspection_report" TEXT,
            PRIMARY KEY("id"),
            FOREIGN KEY("car_id") REFERENCES "cars"("id") ON DELETE RESTRICT
        )
    """)

def accidents(c):
    c.execute("""
        CREATE TABLE IF NOT EXISTS accidents (
            "id" INTEGER,
            "car_id" INTEGER,
            "accident_date" TEXT,
            "description" TEXT,
            PRIMARY KEY("id"),
            FOREIGN KEY("car_id") REFERENCES "cars"("id") ON DELETE RESTRICT
        )
    """)

def electric_car_details(c):
    c.execute("""
        CREATE TABLE IF NOT EXISTS electric_car_details (
            "id" INTEGER,
            "car_id" INTEGER,
            "battery_range" INTEGER CHECK("battery_range" >= 0),
            "charging_type" TEXT,
            PRIMARY KEY("id"),
            FOREIGN KEY("car_id") REFERENCES "cars"("id") ON DELETE RESTRICT
        )
    """)

    
def electric_car_insert(car_id,battery_range,charging_type):
    conn = get_connections()
    cursor = conn.cursor()
    try:
        cursor.execute("""
            INSERT INTO electric_car_details (car_id,battery_range,charging_type)
            VALUES (?,?,?)           
                      """,(car_id,battery_range,charging_type))
        conn.commit()
        return cursor.lastrowid  
    except sqlite3.IntegrityError as error:
        print(error)
        conn.rollback()
        return None 
    finally:
        conn.close()

def used_car_insert(car_id,previous_owners,inspection_report):
    conn = get_connections()
    cursor = conn.cursor()
    try:
        cursor.execute(""" INSERT INTO used_car (car_id,previous_owners,inspection_report) VALUES (?,?,?) """,(car_id,previous_owners,inspection_report))
        conn.commit()
        return cursor.lastrowid
    except sqlite3.IntegrityError as error:
        print(error)
        conn.rollback()
        return None 
    finally:
        conn.close()

def new_car_insert(car_id,warranty_info,delivery_date):
    conn = get_connections()
    cursor = conn.cursor()
    try:
        cursor.execute(""" INSERT INTO new_car (car_id,warranty_info,delivery_date) VALUES (?,?,?) """,(car_id,warranty_info,delivery_date))
        conn.commit()
        return cursor.lastrowid
    except sqlite3.IntegrityError as error:
        print(error)
        conn.rollback()
        return None 
    finally:
        conn.close()
        
        
def search_customer(customer_id):
    conn = get_connections()
    cursor = conn.cursor()
    try:
        query = "SELECT * FROM customers WHERE id = ?"
        cursor.execute(query, (customer_id,))

        if cursor.fetchone() is None:
            print(f"this {customer_id} doesnt exist")
            return None
        else:
            query = "SELECT * FROM customers WHERE id = ?"
            cursor.execute(query, (customer_id,))
            rows = cursor.fetchone()
            return rows
    except sqlite3.Error as error:
        print(f"This id doesnt exist or {error}")
        return None
    finally:
        conn.close()

def search_vin(vin):
    conn = get_connections()
    cursor = conn.cursor()
    try:
        query = "SELECT * FROM cars WHERE vin = ?"
        cursor.execute(query, (vin,))
        rows = cursor.fetchone()

        if rows is None:
            print(f"this {vin} doesnt exist")
            return None

        return rows
    except sqlite3.Error as error:
        print(f"This id doesnt exist or {error}")
        return None
    finally:
        conn.close()
        
def insert_customer(name,budget,preferred_make):
    conn = get_connections()
    cursor = conn.cursor()
    try:
        cursor.execute("""
        INSERT INTO customers(name,budget,preferred_make)
        VALUES(?,?,?)""",(name,budget,preferred_make))
        conn.commit()
        return cursor.lastrowid
    except sqlite3.IntegrityError as error:
        print(error)
        conn.rollback()
        return None
    finally:
        conn.close()
    
def insert_sales_rep(name,commission_rate):
    conn = get_connections()
    cursor = conn.cursor()
    try:
        cursor.execute("""
        INSERT INTO sales_reps (name,commission_rate) 
        VALUES (?,?) """,(name,commission_rate))
        conn.commit()
        return cursor.lastrowid
    except sqlite3.IntegrityError as error:
        print(error)
        conn.rollback()
        return None
    finally:
        conn.close()

def search_sales(sales_id):
    conn = get_connections()
    cursor = conn.cursor()
    try:
        query = "SELECT * FROM sales_reps WHERE id = ?"
        cursor.execute(query, (sales_id,))

        if cursor.fetchone() is None:
            print(f"this {sales_id} doesnt exist")
            return None
        else:
            query = "SELECT * FROM sales_reps WHERE id = ?"
            cursor.execute(query, (sales_id,))
            rows = cursor.fetchone()
            return rows
    except sqlite3.Error as error:
        print(f"This id doesnt exist or {error}")
        return None
    finally:
        conn.close()    

def get_receipt(transaction_id):
    conn = get_connections()
    cursor = conn.cursor()
    try:
        cursor.execute("""
            SELECT t.id AS receipt_id,
                   t.date AS date,
                   t.price AS sale_price,
                   t.commission_amount AS commission,
                   c.vin, c.year, c.make, c.model, c.color,
                   c.price AS listing_price,
                   cu.id AS customer_id, cu.name AS customer_name,
                   r.id AS sales_rep_id, r.name AS sales_rep_name
            FROM transactions t
            JOIN cars c ON c.id = t.car_id
            JOIN customers cu ON cu.id = t.customer_id
            JOIN sales_reps r ON r.id = t.sales_rep_id
            WHERE t.id = ?
        """, (transaction_id,))
        return cursor.fetchone()
    finally:
        conn.close()


