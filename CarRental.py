
import tkinter as tk
import sqlite3
from tkinter import messagebox
import re

class car:
    def __init__(self, root):
        self.root = root
        self.root.title("Car Rental Management System")

        self.conn = sqlite3.connect("vehicle_rental.db")
        self.cursor = self.conn.cursor()

        self.cursor.execute("PRAGMA foreign_keys = ON")
        self.cursor.execute("""
            CREATE TABLE IF NOT EXISTS car (
                regNo TEXT PRIMARY KEY,
                carName TEXT NOT NULL,
                rent REAL NOT NULL,
                status TEXT NOT NULL DEFAULT 'Available'
            )
        """)

        self.cursor.execute("""
            CREATE TABLE IF NOT EXISTS customer (
                customer_id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                mobile TEXT NOT NULL,
                email TEXT NOT NULL,
                licence_no TEXT NOT NULL UNIQUE
                )
        """)

        self.cursor.execute("""
            CREATE TABLE IF NOT EXISTS rental (
                rental_id INTEGER PRIMARY KEY AUTOINCREMENT,
                customer_id INTEGER NOT NULL,
                regNo TEXT NOT NULL,
                rental_date TEXT NOT NULL,
                expected_return_date TEXT NOT NULL,
                actual_return_date TEXT,
                daily_rent REAL NOT NULL,
                status TEXT NOT NULL DEFAULT 'Active',

                FOREIGN KEY (customer_id)
                REFERENCES customer(customer_id),

                FOREIGN KEY (regNo)
                REFERENCES car(regNo)
            )
        """)
        self.cursor.execute("PRAGMA foreign_key_list(rental)")
        print("Foreign keys: ",self.cursor.fetchall())

        self.cursor.execute(
            "SELECT name FROM sqlite_master WHERE type = 'table'"
        )
        print(self.cursor.fetchall())
        self.conn.commit()

        self.showing_available = True
        self.showing_customers = False

        self.width = self.root.winfo_screenwidth()
        self.height = self.root.winfo_screenheight()

        self.root.geometry(f"{self.width}x{self.height}+0+0")

        title = tk.Label(self.root, text="Car Rental Management System", bg="#172554", fg="white", bd=0, font=("Arial", 32, "bold"), pady=15)
        title.pack(side="top", fill="x")

        gap = 30
        margin = 20
        available_width = self.width - (2*margin)-(2*gap)

        side_width = available_width*0.28
        middle_width = available_width*0.44

        frame_height = self.height-180

        left_x = margin
        middle_x = left_x + side_width + gap
        right_x = middle_x + middle_width + gap

        self.mainFrame = tk.Frame(self.root, bg="white", bd=1, relief="solid")
        self.mainFrame.place(width=side_width, height=frame_height, x=left_x, y=115)

        reserveBtn = tk.Button(self.mainFrame, command=self.reserve_car, text="Reserve Car", bg="#2563EB", fg="white", activebackground="#1D4ED8", activeforeground="white", bd=0, relief="flat", width=20, font=("Arial", 16, "bold"), cursor="hand2", pady=12)
        reserveBtn.pack(padx=30, pady=(30, 15), fill="x")

        returnBtn = tk.Button(self.mainFrame,command=self.return_car ,text="Return Car", bg="#2563EB", fg="white", activebackground="#1D4ED8", activeforeground="white", bd=0, relief="flat", width=20, font=("Arial", 16, "bold"), cursor="hand2", pady=12)
        returnBtn.pack(padx=30, pady=15, fill="x")

        self.toggleBtn = tk.Button(self.mainFrame,command=self.toggle_cars,text="Show Rented Cars",bg="#2563EB",fg="white",activebackground="#1D4ED8",activeforeground="white",bd=0,relief="flat",width=20,font=("Arial", 16, "bold"),cursor="hand2",pady=12)
        self.toggleBtn.pack(padx=30, pady=15, fill="x")

        addBtn = tk.Button(self.mainFrame,command=self.add_car_window,text="Add Car",bg="#16A34A",fg="white",activebackground="#15803D",activeforeground="white",bd=0,relief="flat",width=20,font=("Arial", 16, "bold"),cursor="hand2",pady=12)
        addBtn.pack(padx=30, pady=15, fill="x")

        updateBtn = tk.Button(self.mainFrame,command=self.update_car_window,text="Update Car", bg="#D97706",fg="white",activebackground="#B45309",activeforeground="white", bd=0, relief="flat", width=20,font=("Arial", 16, "bold"),cursor="hand2",pady=12)
        updateBtn.pack(padx=30, pady=15, fill="x")

        deleteBtn = tk.Button(self.mainFrame,command=self.delete_car,text="Delete Car",bg="#DC2626",fg="white",activebackground="#B91C1C",activeforeground="white",bd=0,relief="flat",width=20,font=("Arial", 16, "bold"),cursor="hand2",pady=12)
        deleteBtn.pack(padx=30,pady=15, fill="x")

        closeBtn = tk.Button(self.mainFrame, command=self.CloseWindow, text="Close Window", bg="#DC2626", fg="white", activebackground="#B91C1C", activeforeground="white", bd=0, relief="flat", width=20, font=("Arial", 16, "bold"), cursor="hand2", pady=12)
        closeBtn.pack(padx=30, pady=15, fill="x")

        self.showFrame = tk.Frame(self.root, bg="white", bd=1, relief="solid")
        self.showFrame.place(width=middle_width, height=frame_height, x=middle_x, y=115)

        self.list_heading = tk.Label(self.showFrame,text="Available Cars",bg="white",fg="#1E293B",font=("Arial", 22, "bold"),anchor="w",padx=15,pady=10)
        self.list_heading.grid(row=0,column=1,padx=20,pady=(15, 5),sticky="ew")

        self.list = tk.Listbox(self.showFrame,fg="#334155",font=("Arial", 14),bg="#F8FAFC",bd=1,relief="solid",width=45,height=23,selectbackground="#2563EB",selectforeground="white",activestyle="none",highlightthickness=1,highlightbackground="#E2E8F0",highlightcolor="#2563EB")
        self.list.grid(row=1,column=1,padx=20,pady=(5, 20),sticky="nsew")

        self.showFrame.grid_columnconfigure(1, weight=1)
        self.showFrame.grid_rowconfigure(1, weight=1)

        self.customerFrame = tk.Frame(self.root, bg="white", bd = 1, relief = "solid")
        self.customerFrame.place(width=side_width, height=frame_height, x=right_x, y=115)

        self.customer_heading = tk.Label(self.customerFrame,text="Customer Management",bg="white",fg="#1E293B",font=("Arial", 22, "bold"),anchor="w",padx=15,pady=10)
        self.customer_heading.pack(fill="x",pady=15)

        addCustomerBtn = tk.Button(self.customerFrame,command=self.add_customer_window,text="Add Customer",bg="#7C3AED",fg="white",activebackground="#6D28D9",activeforeground="white",bd=0,relief="flat",width=20,font=("Arial", 16, "bold"),cursor="hand2",pady=12)
        addCustomerBtn.pack(padx=20,pady=25)

        viewCustomerBtn = tk.Button(self.customerFrame, command=self.show_customers, text="View Customers", bg="#2563EB", fg="white", activebackground="#1D4ED8", activeforeground="white", bd=0, relief="flat", width=20, font=("Arial", 16, "bold"), cursor="hand2", pady=12)
        viewCustomerBtn.pack(padx=20, pady=15)

        updateCustomerBtn = tk.Button(self.customerFrame, command=self.update_customer_window, text="Update Customer", bg="#D97706", fg="white", activebackground="#B45309", activeforeground="white", bd=0, relief="flat", width=20, font=("Arial", 16, "bold"), cursor="hand2", pady=12)
        updateCustomerBtn.pack(padx=20, pady=15)

        deleteCustomerBtn = tk.Button(self.customerFrame, command=self.delete_customer, text="Delete Customer", bg="#DC2626", fg="white", activebackground="#B91C1C", activeforeground="white", bd=0, relief="flat", width=20, font=("Arial", 16, "bold"), cursor="hand2", pady=12)
        deleteCustomerBtn.pack(padx=20, pady=15)

        self.show_cars()

    def add_customer_window(self):

        self.customer_window = tk.Toplevel(self.root)
        self.customer_window.title("Customer Registration")
        self.customer_window.geometry("500x350")
        self.customer_window.configure(bg="white")

        tk.Label(self.customer_window, text="Customer Name", font=("Arial", 13), bg="white").grid(row=0, column=0, padx=20, pady=15)
        self.customer_name_entry = tk.Entry(self.customer_window, font=("Arial", 13), width=22)
        self.customer_name_entry.grid(row=0, column=1, padx=10, pady=15)

        tk.Label(self.customer_window, text="Mobile Number", font=("Arial", 13), bg="white").grid(row=1, column=0, padx=20, pady=15)
        self.customer_mobile_entry = tk.Entry(self.customer_window, font=("Arial", 13), width=22)
        self.customer_mobile_entry.grid(row=1, column=1, padx=10, pady=15)

        tk.Label(self.customer_window, text="Email Address", font=("Arial", 13), bg="white").grid(row=2, column=0, padx=20, pady=15)
        self.customer_email_entry = tk.Entry(self.customer_window, font=("Arial", 13), width=22)
        self.customer_email_entry.grid(row=2, column=1, padx=10, pady=15)

        tk.Label(self.customer_window, text="Driving Licence", font=("Arial", 13), bg="white").grid(row=3, column=0, padx=20, pady=15)
        self.customer_licence_entry = tk.Entry(self.customer_window, font=("Arial", 13), width=22)
        self.customer_licence_entry.grid(row=3, column=1, padx=10, pady=15)

        register_btn = tk.Button(self.customer_window, text="Register Customer", command=self.save_customer, bg="#16A34A", fg="white", activebackground="#15803D", activeforeground="white", bd=0, relief="flat", font=("Arial", 13, "bold"), cursor="hand2", width=18, pady=8)
        register_btn.grid(row=4, column=0, columnspan=2, pady=20)

    def save_customer(self):

        name = self.customer_name_entry.get().strip()
        mobile = self.customer_mobile_entry.get().strip()
        email = self.customer_email_entry.get().strip()
        licence = self.customer_licence_entry.get().strip().upper()

        if not name or not mobile or not email or not licence:
            messagebox.showwarning(
                "Warning",
                "Please fill all the fields"
            )
            return

        if not re.fullmatch(r"[A-Za-z]+(?: [A-Za-z]+)*",name):
            messagebox.showerror(
                "Invalid Name",
                "Name must contain only alphabets and spaces"
            )
            return
        if not re.fullmatch(r"[6-9][0-9]{9}",mobile):
                    messagebox.showerror(
                        "Invalid Mobile",
                        "Enter 10-digit valid Mobile number"
                    )
                    return
        if not re.fullmatch(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}",email):
                    messagebox.showerror(
                        "Invalid Email",
                        "Enter a valid email address"
                    )
                    return
        if not re.fullmatch(r"[A-Z]{2}[0-9]{2}[0-9]{4}[0-9]{7,11}",licence):
                    messagebox.showerror(
                        "Invalid Licence",
                        "Enter a valid driving licence number"
                    )
                    return

        try:
            self.cursor.execute(
                """
                INSERT INTO customer (name, mobile, email, licence_no)
                VALUES (?,?,?,?)
                """,
                (name,mobile,email,licence)
            )

            self.conn.commit()

            messagebox.showinfo(
                "Success",
                "Customer Registered Successfully"
            )

            self.customer_window.destroy()

        except sqlite3.IntegrityError:
            messagebox.showerror(
                "Duplicate Entry",
                "This driving licenece number is already registered"
            )

    def show_customers(self):
        self.showing_customers = True

        self.list.delete(0,tk.END)

        self.list_heading.config(text="Registered Customers")

        self.cursor.execute(
            "SELECT * FROM customer"
        )

        customers = self.cursor.fetchall()

        if not customers:
            self.list.insert(tk.END,"No customers registered")
            return
        for row in customers:
            self.list.insert(
                tk.END,
                 f"{row[0]} | {row[1]} | {row[2]} | {row[3]} | {row[4]}")

    
    def update_customer_window(self):

        selected = self.list.curselection()

        if not selected:
            messagebox.showwarning(
                "Warning",
                "Please select a customer"
            )
            return

        customer_details = self.list.get(selected[0])
        customer_id = customer_details.split("|")[0].strip()

        self.cursor.execute(
            "SELECT * FROM customer WHERE customer_id = ?",
            (customer_id,)
            )
        
        customer = self.cursor.fetchone()

        if customer is None:
            messagebox.showerror(
                "Error",
                "Customer details not found"
            )
            return

        self.update_customer = tk.Toplevel(self.root)
        self.update_customer.title("Update Customer")
        self.update_customer.geometry("500x350")
        self.update_customer.configure(bg="white")

    
        tk.Label(self.update_customer, text="Customer Name", font=("Arial", 13), bg="white").grid(row=0, column=0, padx=20, pady=15)
        self.update_customer_name = tk.Entry(self.update_customer, font=("Arial", 13), width=22)
        self.update_customer_name.grid(row=0, column=1, padx=10, pady=15)

        tk.Label(self.update_customer, text="Mobile Number", font=("Arial", 13), bg="white").grid(row=1, column=0, padx=20, pady=15)
        self.update_customer_mobile = tk.Entry(self.update_customer, font=("Arial", 13), width=22)
        self.update_customer_mobile.grid(row=1, column=1, padx=10, pady=15)

        tk.Label(self.update_customer, text="Email Address", font=("Arial", 13), bg="white").grid(row=2, column=0, padx=20, pady=15)
        self.update_customer_email = tk.Entry(self.update_customer, font=("Arial", 13), width=22)
        self.update_customer_email.grid(row=2, column=1, padx=10, pady=15)

        tk.Label(self.update_customer, text="Driving Licence", font=("Arial", 13), bg="white").grid(row=3, column=0, padx=20, pady=15)
        self.update_customer_licence = tk.Entry(self.update_customer, font=("Arial", 13), width=22)
        self.update_customer_licence.grid(row=3, column=1, padx=10, pady=15)

        self.update_customer_name.insert(0, customer[1])
        self.update_customer_mobile.insert(0, customer[2])
        self.update_customer_email.insert(0, customer[3])
        self.update_customer_licence.insert(0, customer[4])

        self.update_customer_licence.config(state="readonly")

        save_btn = tk.Button(self.update_customer, text="Save Changes", command=self.save_updated_customer, bg="#16A34A", fg="white", activebackground="#15803D", activeforeground="white", bd=0, relief="flat", font=("Arial", 13, "bold"), cursor="hand2", width=18, pady=8)
        save_btn.grid(row=4, column=0, columnspan=2, pady=20)

        self.selected_customer_id = customer[0]

    
    def save_updated_customer(self):

        name = self.update_customer_name.get().strip()
        mobile = self.update_customer_mobile.get().strip()
        email = self.update_customer_email.get().strip()

        if not name or not mobile or not email:
            messagebox.showwarning(
                "Warning",
                "Please fill all the fields"
                )
            return

        if not re.fullmatch(r"[A-Za-z]+(?: [A-Za-z]+)*", name):
            messagebox.showerror(
                "Invalid Name",
                "Name must contain only alphabets and spaces"
                )
            return

        if not re.fullmatch(r"[6-9][0-9]{9}", mobile):
            messagebox.showerror(
                "Invalid Mobile",
                "Enter a valid 10-digit mobile number"
                )
            return

        if not re.fullmatch(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}", email):
            messagebox.showerror(
                "Invalid Email",
                "Enter a valid email address"
                )
            return

        self.cursor.execute(
            """
            UPDATE customer
            SET name = ?, mobile = ?, email = ?
            WHERE customer_id = ?
            """,
            (name, mobile, email, self.selected_customer_id)
            )

        self.conn.commit()

        messagebox.showinfo(
            "Success",
            "Customer details updated successfully"
            )

        self.update_customer.destroy()

        self.show_customers()

    
    def delete_customer(self):

        if not self.showing_customers:
            messagebox.showwarning(
                "Warning",
                "Please view customer first"
            )
            return
        selected = self.list.curselection()

        if not selected:
            messagebox.showwarning(
                "Warning",
                "Please select a customer"
                )
            return

        customer_details = self.list.get(selected[0])
        customer_id = customer_details.split("|")[0].strip()

        confirm = messagebox.askyesno("Confirm Delete", f"Are you sure you want to delete customer ID {customer_id}?")

        if not confirm:
            return

        self.cursor.execute(
            "DELETE FROM customer WHERE customer_id = ?",
            (customer_id,)
            )

        self.conn.commit()

        messagebox.showinfo(
            "Success",
            "Customer deleted successfully"
            )

        self.show_customers()


    def add_car_window(self):

        self.add_window = tk.Toplevel(self.root)

        self.add_window.title("Add Car")
        self.add_window.geometry("450x300")
        self.add_window.configure(bg="white")

        tk.Label(self.add_window, text="Registration Number", font=("Arial",13),bg="white"
                 ).grid(row=0,column=0,padx=20,pady=20)
        self.reg_entry = tk.Entry(self.add_window,font=("Arial",13),width=20)
        self.reg_entry.grid(row=0,column=1,padx=10,pady=20)

        tk.Label(self.add_window, text="Car Name", font=("Arial",13),bg="white"
                ).grid(row=1,column=0,padx=20,pady=20)
        self.name_entry = tk.Entry(self.add_window,font=("Arial",13),width=20)
        self.name_entry.grid(row=1,column=1,padx=10,pady=20)

        tk.Label(self.add_window, text="Rent per Day", font=("Arial",13),bg="white"
                ).grid(row=2,column=0,padx=20,pady=20)
        self.rent_entry = tk.Entry(self.add_window,font=("Arial",13),width=20)
        self.rent_entry.grid(row=2,column=1,padx=10,pady=20)

        add_btn = tk.Button( self.add_window,text="Add Car",command=self.save_car,bg="#16A34A",fg="white",activebackground="#15803D",activeforeground="white",bd=0,relief="flat",font=("Arial", 13, "bold"),cursor="hand2",width=15,pady=8)
        add_btn.grid(row=3, column=0, columnspan=2, pady=20)

    def save_car(self):

        reg_no = self.reg_entry.get().strip().upper()
        car_name = self.name_entry.get().strip()
        rent = self.rent_entry.get().strip()

        if not reg_no or not car_name or not rent:
            messagebox.showwarning(
                "Warning",
                "Please fill all the fields"
            )
            return

        if not re.fullmatch(r"[A-Z0-9]+",reg_no):
            messagebox.showerror(
                "Invalid Registration",
                "Registration number must contain only letter and numbers"
            )
            return

        if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9 .-]*",car_name):
            messagebox.showerror(
                "Invalid Car name",
                "Car name can only contain only letters, numbers, spaces ,dots and hyphens"
            )
            return

        try:
            rent = float(rent)

            if rent<=0:
                messagebox.showwarning(
                    "Invalid Rent",
                    "rent must be greater than zero"
                )
                return

        except ValueError:
            messagebox.showerror(
                "Invalid Input",
                "Rent must be a number"
            )
            return

        success = self.add_car(reg_no, car_name, rent)

        if success:
            self.add_window.destroy()
        
    
    def add_car(self, reg_no, car_name, rent):
        try:
            self.cursor.execute(
            """
            INSERT INTO car (regNo, carName, rent, status)
            VALUES (?, ?, ?, ?)
            """,
            (reg_no, car_name, rent, "Available")
            )

            self.conn.commit()

            messagebox.showinfo(
                "Success",
                "Car added successfully"
            )

            self.show_cars()
            self.showing_available = True
            self.toggleBtn.config(text="Show Rented Cars")
            return True
        
        except sqlite3.IntegrityError:

            messagebox.showerror(
                "Duplicate Entry",
                "This registration Already Exists"
            )

            return False

    def update_car_window(self):

        selected = self.list.curselection()

        if not selected:
            messagebox.showwarning(
                "Warning",
                "Please select a car"
            )
            return

        car_details = self.list.get(selected[0])
        reg_no = car_details.split("|")[0].strip()

        self.cursor.execute(
            "SELECT * FROM car WHERE regNo = ?",
            (reg_no,)
        )

        car = self.cursor.fetchone()

        if car is None:
            messagebox.showerror(
                "Error",
                "Car details not found"
            )
            return

        self.update_window = tk.Toplevel(self.root)
        self.update_window.title("Update Car")
        self.update_window.geometry("450x300")
        self.update_window.configure(bg="white")

        tk.Label( self.update_window, text="Registration Number", font=("Arial", 13), bg="white"
            ).grid(row=0, column=0, padx=20, pady=20)

        tk.Label(self.update_window, text="Car Name", font=("Arial", 13), bg="white"
            ).grid(row=1, column=0, padx=20, pady=20)

        tk.Label(self.update_window, text="Rent per Day",font=("Arial", 13),bg="white"
            ).grid(row=2, column=0, padx=20, pady=20)

        self.update_reg_entry = tk.Entry( self.update_window, font=("Arial", 13), width=20 )
        self.update_reg_entry.grid( row=0, column=1, padx=10, pady=20 )

        self.update_name_entry = tk.Entry( self.update_window, font=("Arial", 13),width=20)
        self.update_name_entry.grid(row=1, column=1, padx=10, pady=20)

        self.update_rent_entry = tk.Entry(self.update_window,font=("Arial", 13),width=20)
        self.update_rent_entry.grid(row=2, column=1, padx=10, pady=20)

        self.update_reg_entry.insert(0,car[0])
        self.update_name_entry.insert(0,car[1])
        self.update_rent_entry.insert(0,car[2])

        self.update_reg_entry.config(state="readonly")

        save_btn = tk.Button( self.update_window,text="Save Changes", command=self.save_updated_car ,bg="#16A34A",fg="white",activebackground="#15803D",activeforeground="white",bd=0,relief="flat",font=("Arial", 13, "bold"),cursor="hand2",width=15,pady=8)
        save_btn.grid(row=3,column=0,columnspan=2,pady=20)

    def save_updated_car(self):

        reg_no = self.update_reg_entry.get()
        car_name = self.update_name_entry.get().strip()
        car_rent = self.update_rent_entry.get().strip()

        if not car_name or not car_rent:
            messagebox.showwarning(
                "Warning",
                "please fill all the fields"
            )
            return

        if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9 .-]*", car_name):
            messagebox.showerror(
                "Invalid Car Name",
                "Enter a valid car name"
            )
            return

        try:
            rent = float(car_rent)

            if rent <= 0:
                messagebox.showwarning(
                    "Invalid Rent",
                    "Rent must be greater than zero"
                )
                return

        except ValueError:
            messagebox.showerror(
                "Invalid Input",
                "Rent must be a number"
            )
            return

        self.cursor.execute(
            """
            UPDATE car SET carName = ?, rent = ?
            WHERE regno = ?
            """,
            (car_name,rent,reg_no)
        )

        self.conn.commit()

        messagebox.showinfo(
            "success",
            "Car details updated Successfully"
        )

        self.update_window.destroy()

        if self.showing_available:
            self.show_cars()
        else:
            self.show_rented_cars()

    def delete_car(self):

        selected = self.list.curselection()

        if not selected:
            messagebox.showwarning(
                "Warning",
                "Please select a car"
            )
            return

        car_details = self.list.get(selected[0])
        reg_no = car_details.split("|")[0].strip()

        confirm = messagebox.askyesno(
            "Confirm Delete",
            f"are you sure you want to delete {reg_no}?"
        )

        if not confirm:
            return

        self.cursor.execute(
            "DELETE FROM car WHERE regNo = ?",
            (reg_no,)
        )

        self.conn.commit()

        messagebox.showinfo(
            "Success",
            "Car deleted successfully"
        )

        if self.showing_available:
            self.show_cars()
        else:
            self.show_rented_cars()

    def show_cars(self):
        self.showing_customers = False

        self.list.delete(0,tk.END)

        self.list_heading.config(text="Available Cars")

        self.cursor.execute(
            "SELECT * FROM car WHERE status = ?",
            ("Available",)
        )
        cars = self.cursor.fetchall()

        for row in cars:

            self.list.insert(
                tk.END,
                f"{row[0]} | {row[1]} | Rs. {row[2]}"
            )

    def show_rented_cars(self):
        self.showing_customers = False

        self.list.delete(0,tk.END)

        self.list_heading.config(text="Rented Cars")

        self.cursor.execute(
            "SELECT * FROM car WHERE status = ?",
            ("Rented",)
        )

        rented_cars = self.cursor.fetchall()

        for row in rented_cars:
            self.list.insert(
                tk.END,
                f"{row[0]} | {row[1]} | Rs. {row[2]}"
            )

    def toggle_cars(self):
        if self.showing_customers:
            self.show_cars()
            self.showing_available = True
            self.toggleBtn.config(text="Show Rented Cars")
            return

        if self.showing_available:
            self.show_rented_cars()
            self.toggleBtn.config(text="Show Available Cars")
            self.showing_available = False
        else:
            self.show_cars()
            self.toggleBtn.config(text="Show Rented Cars")
            self.showing_available = True

    def reserve_car(self):

        if not self.showing_available:
            messagebox.showwarning(
                "Warning",
                "Please show available Cars First"
            )
            return

        selected = self.list.curselection()

        if not selected:
            messagebox.showwarning("Warning","Please select a car")
            return

        car_details = self.list.get(selected[0])
        reg_no = car_details.split("|")[0].strip()

        self.select_customer(reg_no)

    def select_customer(self, reg_no):

        customer_window = tk.Toplevel(self.root)
        customer_window.title("Select Customer")
        customer_window.geometry("600x450")
        customer_window.resizable(False,False)

        tk.Label(customer_window, text="Select Customer", font=("Arial", 20, "bold")).pack(pady=15)

        customer_list = tk.Listbox(customer_window, width=75, height=12, font=("Arial", 11))
        customer_list.pack(padx=20, pady=10)

        self.cursor.execute("SELECT customer_id, name, mobile, licence_no FROM customer")
        customers = self.cursor.fetchall()

        for customer in customers:
            customer_list.insert(tk.END,f"{customer[0]} | {customer[1]} | {customer[2]} | {customer[3]}")

        def confirm_customer():
            selected = customer_list.curselection()

            if not selected:
                messagebox.showwarning("warning", "Please select a customer", parent=customer_window)
                return

            customer_id = customers[selected[0]][0]

            self.selected_customer_id = customer_id
            self.selected_reg_no = reg_no

            messagebox.showinfo("Success", f"Customer selected: {customers[selected[0]][1]}", parent=customer_window)

            customer_window.destroy()

        tk.Button(customer_window, text="Confirm Customer", command=confirm_customer).pack(pady=15)

        if not customers:
            customer_list.insert(tk.END,"No customers registered")

    def return_car(self):

        if self.showing_available:
            messagebox.showwarning(
                "Warning",
                "Please show rented cars first"
            )
            return

        selected = self.list.curselection()

        if not selected:
            messagebox.showwarning(
                "Warning",
                "Please select a car"
            )
            return

        car_details = self.list.get(selected[0])

        reg_no = car_details.split("|")[0].strip()

        self.cursor.execute(
            "UPDATE car SET status = ? WHERE regNo = ?",
            ("Available", reg_no)
        )

        self.conn.commit()

        messagebox.showinfo(
            "Success",
            "Car returned successfully"
        )

        self.show_rented_cars()
    
    def CloseWindow(self):
        self.conn.close()
        self.root.destroy()
        
root = tk.Tk()
obj = car(root)
# obj.add_car("MH21AB1234", "Swift", 1500)
# obj.add_car("MH12CD5678", "Baleno", 1800)
# obj.add_car("MH14EF9012", "Honda City", 2500)
root.mainloop()
