from db.db_connection import get_db_connection
from models.customer import Customer
from models.account import SavingsAccount, CurrentAccount
import bcrypt
import logging
import random
import smtplib
from email.mime.text import MIMEText

logger = logging.getLogger(__name__)
logging.basicConfig(level=logging.INFO)


class BankSystem:
    def __init__(self):
        self.conn = get_db_connection()
        self.cursor = self.conn.cursor(dictionary=True)
        self.otp_store = {}  # Temporary storage for OTPs {user_key: otp}

    # ------------------- SECURITY -------------------
    def hash_password(self, password: str) -> str:
        """Return bcrypt hashed password (utf-8 string)."""
        return bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')

    # ------------------- ADMIN -------------------
    def register_admin(self, username, password, name, email=None):
        try:
            hashed_pw = self.hash_password(password)
            self.cursor.execute(
                "INSERT INTO admins (username, password, name, email) VALUES (%s, %s, %s, %s)",
                (username, hashed_pw, name, email)
            )
            self.conn.commit()
            logger.info("Registered new admin %s", username)
        except Exception as e:
            logger.exception("Failed to register admin: %s", e)
            self.conn.rollback()
            raise

    def authenticate_admin(self, username, password):
        try:
            self.cursor.execute("SELECT * FROM admins WHERE username=%s", (username,))
            admin = self.cursor.fetchone()
            if admin and bcrypt.checkpw(password.encode('utf-8'), admin['password'].encode('utf-8')):
                return admin
            return None
        except Exception as e:
            logger.exception("Admin authentication error: %s", e)
            return None

    def view_admins(self):
        try:
            self.cursor.execute("SELECT admin_id, username, name, email, created_at FROM admins")
            return self.cursor.fetchall()
        except Exception as e:
            logger.exception("Error fetching admins: %s", e)
            return []

    # ------------------- PASSWORD UPDATES -------------------
    def update_admin_password(self, admin_id, new_password):
        try:
            hashed_pw = self.hash_password(new_password)
            self.cursor.execute(
                "UPDATE admins SET password=%s WHERE admin_id=%s",
                (hashed_pw, admin_id)
            )
            if self.cursor.rowcount == 0:
                raise Exception("Admin not found")
            self.conn.commit()
            logger.info("Updated password for admin %s", admin_id)
        except Exception as e:
            logger.exception("Failed to update admin password: %s", e)
            self.conn.rollback()
            raise

    def update_employee_password(self, employee_id, new_password):
        try:
            hashed_pw = self.hash_password(new_password)
            self.cursor.execute(
                "UPDATE login SET password=%s WHERE employee_id=%s AND role='Employee'",
                (hashed_pw, employee_id)
            )
            if self.cursor.rowcount == 0:
                raise Exception("Employee not found")
            self.conn.commit()
            logger.info("Updated password for employee %s", employee_id)
        except Exception as e:
            logger.exception("Failed to update employee password: %s", e)
            self.conn.rollback()
            raise

    def update_customer_password(self, customer_id, new_password):
        try:
            hashed_pw = self.hash_password(new_password)
            self.cursor.execute(
                "SELECT username FROM login WHERE id_name IN (SELECT id_name FROM customers WHERE customer_id=%s)",
                (customer_id,)
            )
            row = self.cursor.fetchone()
            if not row:
                raise Exception("Customer not found")
            username = row['username']
            self.cursor.execute(
                "UPDATE login SET password=%s WHERE username=%s AND role='Customer'",
                (hashed_pw, username)
            )
            self.conn.commit()
            logger.info("Updated password for customer %s", customer_id)
        except Exception as e:
            logger.exception("Failed to update customer password: %s", e)
            self.conn.rollback()
            raise

    # ------------------- REGISTER / LOGIN -------------------
    def register_login(self, username, password, role, id_name=None, id_value=None, employee_id=None, document_path=None):
        try:
            password_hash = self.hash_password(password)
            query = """
                INSERT INTO login (username, password, role, id_name, id_value, employee_id, document_path)
                VALUES (%s, %s, %s, %s, %s, %s, %s)
            """
            self.cursor.execute(query, (username, password_hash, role, id_name, id_value, employee_id, document_path))
            self.conn.commit()
            logger.info("Registered login for %s (role=%s)", username, role)
        except Exception as e:
            logger.exception("Failed to register login: %s", e)
            self.conn.rollback()
            raise

    def authenticate_user(self, username, password, id_name=None, id_value=None, employee_id=None):
        try:
            if id_name and id_value:
                query = "SELECT * FROM login WHERE username=%s AND id_name=%s AND id_value=%s AND role='Customer'"
                self.cursor.execute(query, (username, id_name, id_value))
            elif employee_id:
                query = "SELECT * FROM login WHERE username=%s AND employee_id=%s AND role='Employee'"
                self.cursor.execute(query, (username, employee_id))
            else:
                return None

            user = self.cursor.fetchone()
            if not user:
                return None
            stored = user.get("password")
            if stored and bcrypt.checkpw(password.encode('utf-8'), stored.encode('utf-8')):
                return user
            return None
        except Exception as e:
            logger.exception("Authentication error: %s", e)
            return None

    # ------------------- CUSTOMER -------------------
    def register_customer(self, username, password, name, address, phone, document_path=None):
        try:
            self.cursor.execute(
                "INSERT INTO customers (name, address, phone) VALUES (%s, %s, %s)",
                (name, address, phone)
            )
            self.conn.commit()
            customer_id = self.cursor.lastrowid
            self.register_login(username, password, "Customer", "customer_id", str(customer_id), None, document_path)
            logger.info("Created customer id=%s name=%s", customer_id, name)
            return customer_id
        except Exception as e:
            logger.exception("Failed to register customer: %s", e)
            self.conn.rollback()
            raise

    def get_customer_by_id(self, customer_id):
        try:
            self.cursor.execute("SELECT * FROM customers WHERE customer_id = %s", (customer_id,))
            return self.cursor.fetchone()
        except Exception as e:
            logger.exception("Error fetching customer by id: %s", e)
            return None

    def get_customers_by_name(self, name):
        try:
            self.cursor.execute("SELECT * FROM customers WHERE name = %s", (name,))
            return self.cursor.fetchall()
        except Exception as e:
            logger.exception("Error fetching customers by name: %s", e)
            return []

    # ------------------- EMPLOYEE -------------------
    def register_employee(self, username, password, document_path=None):
        try:
            self.cursor.execute(
                "SELECT employee_id FROM login WHERE role='Employee' AND employee_id IS NOT NULL ORDER BY employee_id DESC LIMIT 1"
            )
            last = self.cursor.fetchone()
            if last and last.get("employee_id"):
                emp_str = last.get("employee_id")
                try:
                    last_num = int(emp_str.replace("EMP", ""))
                except Exception:
                    last_num = 0
                new_id = f"EMP{last_num + 1:03d}"
            else:
                new_id = "EMP001"
            self.register_login(username, password, "Employee", None, None, new_id, document_path)
            logger.info("Registered employee %s with id %s", username, new_id)
            return new_id
        except Exception as e:
            logger.exception("Failed to register employee: %s", e)
            self.conn.rollback()
            raise

    # ------------------- ACCOUNTS -------------------
    def open_account(self, customer_id, account_type, initial_deposit=0):
        try:
            query = "INSERT INTO accounts (customer_id, account_type, balance) VALUES (%s, %s, %s)"
            self.cursor.execute(query, (customer_id, account_type, initial_deposit))
            self.conn.commit()
            return self.cursor.lastrowid
        except Exception as e:
            logger.exception("Failed to open account: %s", e)
            self.conn.rollback()
            raise

    def deposit(self, account_number, amount):
        try:
            self.cursor.execute("UPDATE accounts SET balance = balance + %s WHERE account_number = %s", (amount, account_number))
            self.cursor.execute("SELECT balance FROM accounts WHERE account_number = %s", (account_number,))
            row = self.cursor.fetchone()
            if not row:
                raise Exception("Account not found")
            new_balance = row.get("balance")
            self.cursor.execute(
                "INSERT INTO transactions (account_number, txn_type, amount, balance_after_txn, timestamp) VALUES (%s, 'Deposit', %s, %s, NOW())",
                (account_number, amount, new_balance)
            )
            self.conn.commit()
            return new_balance
        except Exception as e:
            logger.exception("Deposit failed: %s", e)
            self.conn.rollback()
            raise

    def withdraw(self, account_number, amount):
        try:
            self.cursor.execute("SELECT balance FROM accounts WHERE account_number = %s", (account_number,))
            row = self.cursor.fetchone()
            if not row:
                raise Exception("Account not found")
            balance = row.get("balance", 0)
            if amount > balance:
                raise Exception("Insufficient balance")
            self.cursor.execute("UPDATE accounts SET balance = balance - %s WHERE account_number = %s", (amount, account_number))
            self.cursor.execute("SELECT balance FROM accounts WHERE account_number = %s", (account_number,))
            row2 = self.cursor.fetchone()
            new_balance = row2.get("balance")
            self.cursor.execute(
                "INSERT INTO transactions (account_number, txn_type, amount, balance_after_txn, timestamp) VALUES (%s, 'Withdraw', %s, %s, NOW())",
                (account_number, amount, new_balance)
            )
            self.conn.commit()
            return new_balance
        except Exception as e:
            logger.exception("Withdraw failed: %s", e)
            self.conn.rollback()
            raise

    def get_statement(self, account_number):
        try:
            self.cursor.execute("SELECT * FROM transactions WHERE account_number = %s ORDER BY timestamp DESC", (account_number,))
            return self.cursor.fetchall()
        except Exception as e:
            logger.exception("Error fetching statement: %s", e)
            return []

    def generate_report(self):
        try:
            self.cursor.execute("SELECT * FROM customers")
            return self.cursor.fetchall()
        except Exception as e:
            logger.exception("Error generating report: %s", e)
            return []

    # ------------------- DELETIONS -------------------
    def delete_customer(self, customer_id):
        try:
            self.cursor.execute("SELECT account_number FROM accounts WHERE customer_id = %s", (customer_id,))
            account_rows = self.cursor.fetchall()
            for row in account_rows:
                self.cursor.execute("DELETE FROM transactions WHERE account_number = %s", (row.get("account_number"),))
            self.cursor.execute("DELETE FROM accounts WHERE customer_id = %s", (customer_id,))
            self.cursor.execute("DELETE FROM customers WHERE customer_id = %s", (customer_id,))
            self.conn.commit()
        except Exception as e:
            logger.exception("Failed to delete customer: %s", e)
            self.conn.rollback()
            raise

    def delete_account(self, account_number):
        try:
            self.cursor.execute("DELETE FROM transactions WHERE account_number = %s", (account_number,))
            self.cursor.execute("DELETE FROM accounts WHERE account_number = %s", (account_number,))
            self.conn.commit()
        except Exception as e:
            logger.exception("Failed to delete account: %s", e)
            self.conn.rollback()
            raise

    def delete_transaction(self, transaction_id):
        try:
            self.cursor.execute("DELETE FROM transactions WHERE transaction_id = %s", (transaction_id,))
            self.conn.commit()
        except Exception as e:
            logger.exception("Failed to delete transaction: %s", e)
            self.conn.rollback()
            raise

    # ------------------- OTP / FORGOT PASSWORD -------------------
    def generate_otp(self):
        return str(random.randint(100000, 999999))

    def send_email(self, to_email, subject, body):
        try:
            sender_email = "yourbank@example.com"
            sender_password = "yourpassword"
            msg = MIMEText(body)
            msg['Subject'] = subject
            msg['From'] = sender_email
            msg['To'] = to_email
            server = smtplib.SMTP('smtp.gmail.com', 587)
            server.starttls()
            server.login(sender_email, sender_password)
            server.sendmail(sender_email, to_email, msg.as_string())
            server.quit()
            logger.info("OTP email sent to %s", to_email)
        except Exception as e:
            logger.exception("Failed to send email: %s", e)

    def request_password_reset(self, role, email_or_phone):
        """
        Request OTP for password reset. Returns True if OTP sent successfully.
        """
        try:
            if role == "Admin":
                self.cursor.execute("SELECT admin_id, email FROM admins WHERE email=%s", (email_or_phone,))
            elif role == "Employee":
                self.cursor.execute("SELECT employee_id, email FROM login WHERE role='Employee' AND email=%s", (email_or_phone,))
            elif role == "Customer":
                self.cursor.execute(
                    "SELECT c.customer_id, c.phone FROM customers c JOIN login l ON c.customer_id = l.id_value::int "
                    "WHERE l.role='Customer' AND (c.phone=%s OR l.username=%s)", (email_or_phone, email_or_phone)
                )
            else:
                return False, "Invalid role"

            user = self.cursor.fetchone()
            if not user:
                return False, "User not found"

            otp = self.generate_otp()
            user_key = None

            if role == "Admin":
                user_key = f"admin_{user['admin_id']}"
                self.otp_store[user_key] = otp
                self.send_email(user['email'], "OTP for Password Reset", f"Your OTP is {otp}")
            elif role == "Employee":
                user_key = f"emp_{user['employee_id']}"
                self.otp_store[user_key] = otp
                self.send_email(user['email'], "OTP for Password Reset", f"Your OTP is {otp}")
            elif role == "Customer":
                user_key = f"cust_{user['customer_id']}"
                self.otp_store[user_key] = otp
                logger.info("OTP for customer %s: %s", user['customer_id'], otp)  # replace with SMS sending in production

            return True, "OTP sent successfully"
        except Exception as e:
            logger.exception("Failed to send OTP: %s", e)
            return False, str(e)

    def reset_password_with_otp(self, role, user_id, otp, new_password):
        """
        Verify OTP and update password
        """
        try:
            key = f"{role[:4].lower()}_{user_id}"
            if key not in self.otp_store or self.otp_store[key] != otp:
                return False, "Invalid OTP"

            if role == "Admin":
                self.update_admin_password(user_id, new_password)
            elif role == "Employee":
                self.update_employee_password(user_id, new_password)
            elif role == "Customer":
                self.update_customer_password(user_id, new_password)
            else:
                return False, "Invalid role"

            del self.otp_store[key]
            return True, "Password updated successfully"
        except Exception as e:
            logger.exception("Failed to reset password: %s", e)
            return False, str(e)

    # ------------------- CLEANUP -------------------
    def close(self):
        try:
            self.cursor.close()
            self.conn.close()
        except Exception as e:
            logger.exception("Error closing DB connection: %s", e)
