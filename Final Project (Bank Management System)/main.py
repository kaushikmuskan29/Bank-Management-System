from bank import BankSystem

def main():
    bank = BankSystem()
    print("\n🏦 Welcome to the Bank Management System 🏦")

    while True:
        print("\n ---- Main Menu ----")
        print("1. Register Admin")
        print("2. Login")
        print("3. Exit")

        try:
            choice = int(input("Enter your choice (1-3): "))
        except ValueError:
            print("❌ Invalid input. Please enter a number (1-3).")
            continue

        # ---------------- Register Admin ----------------
        if choice == 1:
            print("\n 👑 Register New Admin ")
            username = input("Enter Admin Username: ")
            password = input("Enter Password: ")
            try:
                bank.register_admin(username, password)
                print("✅ Admin registered successfully!")
            except Exception as e:
                print("❌ Error registering admin:", e)

        # ---------------- Login ----------------
        elif choice == 2:
            print("\n🔑 Please log in to continue:")
            username = input("Enter Username: ")
            password = input("Enter Password: ")
            role_choice = input("Are you a Customer, Employee, or Admin? (c/e/a): ").strip().lower()

            user = None
            if role_choice == 'c':
                id_name = input("Enter Gov ID Name (Aadhaar/PAN/etc): ")
                id_value = input("Enter Gov ID Value: ")
                user = bank.authenticate_user(username, password, id_name=id_name, id_value=id_value)
            elif role_choice == 'e':
                employee_id = input("Enter Employee ID: ")
                user = bank.authenticate_user(username, password, employee_id=employee_id)
            elif role_choice == 'a':
                user = bank.authenticate_user(username, password, is_admin=True)

            if not user:
                print("❌ Login failed! Invalid credentials.")
                continue

            role = user["role"].lower()
            print(f"\n✅ Login successful! Logged in as {role.capitalize()}.")

            # ---------------- Role-Based Menu ----------------
            while True:
                print("\n ---- Bank Management System ----")

                # ---------- Admin Menu ----------
                if role == "admin":
                    print("1. Register Employee")
                    print("2. View All Employees")
                    print("3. Delete Employee")
                    print("4. View All Customers")
                    print("5. Delete Customer")
                    print("6. View All Accounts")
                    print("7. Delete Account")
                    print("8. Logout")

                    try:
                        ch = int(input("Enter your choice (1-8): "))
                    except ValueError:
                        print("❌ Invalid input. Enter 1-8.")
                        continue

                    if ch == 1:
                        username = input("Enter Employee Username: ")
                        password = input("Enter Password: ")
                        document_path = input("Enter Document Path (or press Enter to skip): ") or None
                        bank.register_employee(username, password, document_path)
                        print("✅ Employee registered successfully!")

                    elif ch == 2:
                        employees = bank.get_all_employees()
                        for emp in employees:
                            print(emp)

                    elif ch == 3:
                        emp_id = int(input("Enter Employee ID to delete: "))
                        bank.delete_employee(emp_id)
                        print("🗑️ Employee deleted successfully!")

                    elif ch == 4:
                        report = bank.generate_report()
                        for customer in report:
                            print(customer)

                    elif ch == 5:
                        cust_id = int(input("Enter Customer ID to delete: "))
                        bank.delete_customer(cust_id)
                        print("🗑️ Customer deleted successfully!")

                    elif ch == 6:
                        accounts = bank.get_all_accounts()
                        for acc in accounts:
                            print(acc)

                    elif ch == 7:
                        acc_no = int(input("Enter Account Number to delete: "))
                        bank.delete_account(acc_no)
                        print("🗑️ Account deleted successfully!")

                    elif ch == 8:
                        print("👋 Logging out. Goodbye Admin! 👑")
                        break
                    else:
                        print("❌ Invalid choice. Enter 1-8.")

                # ---------- Customer Menu ----------
                elif role == "customer":
                    print("1. Deposit")
                    print("2. Withdraw")
                    print("3. Check Balance")
                    print("4. View Transaction History")
                    print("5. Logout")

                    try:
                        ch = int(input("Enter your choice (1-5): "))
                    except ValueError:
                        print("❌ Invalid input. Please enter 1-5.")
                        continue

                    if ch == 1:
                        try:
                            acc_no = int(input("Enter Account Number: "))
                            amount = float(input("Enter Deposit Amount: "))
                            bank.deposit(acc_no, amount, performed_by=user["username"])
                            print("💰 Deposit successful!")
                        except Exception as e:
                            print("❌ Error:", e)

                    elif ch == 2:
                        try:
                            acc_no = int(input("Enter Account Number: "))
                            amount = float(input("Enter Withdrawal Amount: "))
                            bank.withdraw(acc_no, amount, performed_by=user["username"])
                            print("💸 Withdrawal successful!")
                        except Exception as e:
                            print("❌ Error:", e)

                    elif ch == 3:
                        try:
                            acc_no = int(input("Enter Account Number: "))
                            balance = bank.get_balance(acc_no)
                            print(f"💳 Current Balance: {balance}")
                        except Exception as e:
                            print("❌ Error:", e)

                    elif ch == 4:
                        try:
                            acc_no = int(input("Enter Account Number: "))
                            statement = bank.get_statement(acc_no)
                            if statement:
                                print("\n📜 Transaction History:")
                                for row in statement:
                                    print(row)
                            else:
                                print("No transactions found.")
                        except Exception as e:
                            print("❌ Error:", e)

                    elif ch == 5:
                        print("👋 Logging out. Have a great day! ✨")
                        break
                    else:
                        print("❌ Invalid choice. Enter 1-5.")

                # ---------- Employee Menu ----------
                elif role == "employee":
                    print("1. Register Customer")
                    print("2. Open Account")
                    print("3. Deposit")
                    print("4. Withdraw")
                    print("5. Fetch Customer by ID")
                    print("6. Fetch Customer by Name")
                    print("7. Show Account Statement")
                    print("8. Show All Customers")
                    print("9. Delete Customer")
                    print("10. Delete Account")
                    print("11. Delete Transaction")
                    print("12. Logout")

                    try:
                        ch = int(input("Enter your choice (1-12): "))
                    except ValueError:
                        print("❌ Invalid input. Enter 1-12.")
                        continue

                    if ch == 1:
                        # Register customer
                        name = input("Enter Customer Name: ")
                        gov_id_name = input("Enter Gov ID Name (e.g., Aadhaar, PAN): ")
                        gov_id_value = input("Enter Gov ID Value: ")
                        cust_username = input("Set Username: ")
                        cust_password = input("Set Password: ")
                        try:
                            cust_id = bank.register_customer(
                                username=cust_username,
                                password=cust_password,
                                id_name=gov_id_name,
                                id_value=gov_id_value,
                                name=name
                            )
                            print(f"✅ Customer registered successfully with ID: {cust_id}")
                        except Exception as e:
                            print("❌ Error registering customer:", e)

                    elif ch == 2:
                        # Open account
                        try:
                            cust_id = int(input("Enter Customer ID: "))
                            acc_type = input("Enter Account Type (savings/current): ").lower()
                            initial = float(input("Enter Initial Deposit: "))
                            acc_no = bank.open_account(cust_id, acc_type, initial)
                            print(f"🏦 Account opened successfully. Account Number: {acc_no}")
                        except Exception as e:
                            print("❌ Error:", e)

                    elif ch == 3:
                        try:
                            acc_no = int(input("Enter Account Number: "))
                            amount = float(input("Enter Deposit Amount: "))
                            bank.deposit(acc_no, amount, performed_by=user["employee_id"])
                            print("💰 Deposit successful!")
                        except Exception as e:
                            print("❌ Error:", e)

                    elif ch == 4:
                        try:
                            acc_no = int(input("Enter Account Number: "))
                            amount = float(input("Enter Withdrawal Amount: "))
                            bank.withdraw(acc_no, amount, performed_by=user["employee_id"])
                            print("💸 Withdrawal successful!")
                        except Exception as e:
                            print("❌ Error:", e)

                    elif ch == 5:
                        try:
                            cust_id = int(input("Enter Customer ID: "))
                            customer = bank.get_customer_by_id(cust_id)
                            if customer:
                                print(customer if isinstance(customer, dict) else vars(customer))
                            else:
                                print("❌ Customer not found.")
                        except Exception as e:
                            print("❌ Error:", e)

                    elif ch == 6:
                        name = input("Enter Customer Name: ")
                        customers = bank.get_customers_by_name(name)
                        if customers:
                            for cust in customers:
                                print(cust if isinstance(cust, dict) else vars(cust))
                        else:
                            print("❌ No customers found with that name.")

                    elif ch == 7:
                        try:
                            acc_no = int(input("Enter Account Number: "))
                            statement = bank.get_statement(acc_no)
                            for row in statement:
                                print(row)
                        except Exception as e:
                            print("❌ Error:", e)

                    elif ch == 8:
                        report = bank.generate_report()
                        for customer in report:
                            print(customer)

                    elif ch == 9:
                        try:
                            cust_id = int(input("Enter Customer ID to delete: "))
                            bank.delete_customer(cust_id)
                            print("🗑️ Customer deleted successfully!")
                        except Exception as e:
                            print("❌ Error:", e)

                    elif ch == 10:
                        try:
                            acc_no = int(input("Enter Account Number to delete: "))
                            bank.delete_account(acc_no)
                            print("🗑️ Account deleted successfully!")
                        except Exception as e:
                            print("❌ Error:", e)

                    elif ch == 11:
                        try:
                            txn_id = int(input("Enter Transaction ID to delete: "))
                            bank.delete_transaction(txn_id)
                            print("🗑️ Transaction deleted successfully!")
                        except Exception as e:
                            print("❌ Error:", e)

                    elif ch == 12:
                        print("👋 Logging out. Goodbye! Have a productive day! 🌟")
                        break
                    else:
                        print("❌ Invalid choice. Enter 1-12.")

        # ---------------- Exit ----------------
        elif choice == 3:
            print("👋 Thank you for using the Bank Management System! Stay safe & prosperous! 💼✨")
            break
        else:
            print("❌ Invalid option. Please enter 1-3.")

    bank.close()

if __name__ == "__main__":
    main()
