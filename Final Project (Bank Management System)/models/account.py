from models.transaction import Transaction

class Account:
    def __init__(self, account_number, balance=0):
        self.account_number = account_number
        self.balance = balance
        self.transactions = []

    def deposit(self, amount):
        self.balance += amount
        txn = Transaction("Deposit", amount, self.balance)
        self.transactions.append(txn)
        return txn

    def withdraw(self, amount):
        if amount > self.balance:
            raise Exception("Insufficient balance")
        self.balance -= amount
        txn = Transaction("Withdraw", amount, self.balance)
        self.transactions.append(txn)
        return txn


class SavingsAccount(Account):
    def __init__(self, account_number, balance=0, interest_rate=0.03):
        super().__init__(account_number, balance)
        self.interest_rate = interest_rate

    def apply_interest(self):
        interest = self.balance * self.interest_rate
        return self.deposit(interest)


class CurrentAccount(Account):
    def __init__(self, account_number, balance=0, overdraft_limit=10000):
        super().__init__(account_number, balance)
        self.overdraft_limit = overdraft_limit

    def withdraw(self, amount):
        if amount > self.balance + self.overdraft_limit:
            raise Exception("Overdraft limit exceeded")
        self.balance -= amount
        txn = Transaction("Withdraw", amount, self.balance)
        self.transactions.append(txn)
        return txn







