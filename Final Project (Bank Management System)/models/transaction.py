import datetime

class Transaction:
    def __init__(self, txn_type, amount, balance_after_txn, timestamp=None):
        self.txn_type = txn_type
        self.amount = amount
        self.balance_after_txn = balance_after_txn
        self.timestamp = timestamp if timestamp else datetime.datetime.now()

    def __str__(self):
        return f"{self.timestamp} | {self.txn_type} | Rs.{self.amount} | Balance After Txn: Rs.{self.balance_after_txn}"
