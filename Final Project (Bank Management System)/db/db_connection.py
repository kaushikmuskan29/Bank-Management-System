import mysql.connector

def get_db_connection():
    return mysql.connector.connect(
    host="localhost",
    user="root",
    password="Himanshu2006",
    database="bank_system"
)

