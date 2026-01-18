import unittest
from bank import BankSystem

class TestBankSystem(unittest.TestCase):
    def setUp(self):
        self.bank = BankSystem()
        # Register dummy customer (username, password, id_name, id_value)
        self.cid = self.bank.register_customer("test_user", "password123", "Aadhar", "1234567890")
        self.acc_no = self.bank.open_account(self.cid, "savings", 1000)

    # ---------------- Customer Tests ----------------
    def test_customer_registration(self):
        cid = self.bank.register_customer("new_user", "pass456", "PAN", "ABCDE1234F")
        customer = self.bank.get_customer_by_id(cid)
        self.assertIsNotNone(customer)
        self.assertEqual(customer.username, "new_user")

    def test_account_opening(self):
        acc_no = self.bank.open_account(self.cid, "current", 2000)
        self.assertIsNotNone(acc_no)

    def test_deposit_and_withdraw(self):
        before = len(self.bank.get_statement(self.acc_no))
        self.bank.deposit(self.acc_no, 500)
        after = len(self.bank.get_statement(self.acc_no))
        self.assertGreater(after, before)

        self.bank.withdraw(self.acc_no, 200)
        after_withdraw = len(self.bank.get_statement(self.acc_no))
        self.assertGreater(after_withdraw, after)

    def test_generate_report(self):
        report = self.bank.generate_report()
        self.assertTrue(any(c['customer_id'] == self.cid for c in report))

    def test_delete_transaction(self):
        self.bank.deposit(self.acc_no, 1000)
        statement = self.bank.get_statement(self.acc_no)
        txn_id = statement[-1]['transaction_id']
        self.bank.delete_transaction(txn_id)
        new_statement = self.bank.get_statement(self.acc_no)
        self.assertTrue(all(txn['transaction_id'] != txn_id for txn in new_statement))

    def test_delete_account_and_customer(self):
        self.bank.delete_account(self.acc_no)
        self.assertFalse(self.bank.get_statement(self.acc_no))

        self.bank.delete_customer(self.cid)
        self.assertIsNone(self.bank.get_customer_by_id(self.cid))

    # ---------------- Admin Tests ----------------
    def test_admin_registration_and_login(self):
        self.bank.register_admin("superadmin", "admin123")
        admin = self.bank.authenticate_user("superadmin", "admin123", is_admin=True)
        self.assertIsNotNone(admin)
        self.assertEqual(admin["role"], "admin")

    def test_admin_registers_employee(self):
        self.bank.register_admin("superadmin", "admin123")
        self.bank.authenticate_user("superadmin", "admin123", is_admin=True)

        self.bank.register_employee("emp1", "emp123")
        employees = self.bank.get_all_employees()
        self.assertTrue(any(emp['username'] == "emp1" for emp in employees))

    def test_admin_delete_employee(self):
        self.bank.register_admin("superadmin", "admin123")
        self.bank.authenticate_user("superadmin", "admin123", is_admin=True)

        emp_id = self.bank.register_employee("emp2", "emp456")
        self.bank.delete_employee(emp_id)
        employees = self.bank.get_all_employees()
        self.assertTrue(all(emp['employee_id'] != emp_id for emp in employees))

    def test_admin_view_accounts_and_customers(self):
        self.bank.register_admin("superadmin", "admin123")
        self.bank.authenticate_user("superadmin", "admin123", is_admin=True)

        accounts = self.bank.get_all_accounts()
        customers = self.bank.generate_report()
        self.assertGreaterEqual(len(accounts), 1)
        self.assertGreaterEqual(len(customers), 1)

    def tearDown(self):
        self.bank.close()

if __name__ == '__main__':
    unittest.main()
