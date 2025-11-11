# db_utils.py
import mysql.connector
from mysql.connector import Error
import os

def get_connection():
    """
    Return a MySQL connection object. Change credentials as needed.
    """
    try:
        conn = mysql.connector.connect(
            host=os.getenv("DB_HOST", "localhost"),
            user=os.getenv("DB_USER", "root"),
            password=os.getenv("DB_PASSWORD", "Harshit@123"),  # change this in production
            database=os.getenv("DB_NAME", "smart_healthcare")
        )
        return conn
    except Error as e:
        raise RuntimeError(f"Database connection error: {e}")
