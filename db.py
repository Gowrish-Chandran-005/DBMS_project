"""
Database connection helper moved out of DBMS to avoid circular imports.
"""
from tkinter import messagebox
import mysql.connector
from mysql.connector import Error
import os


class DatabaseConnection:
    """Handles all MySQL database connections with error handling"""

    @staticmethod
    def create_connection():
        """Create and return a MySQL connection"""
        try:
            # Allow overriding via environment variables for flexibility
            db_host = os.environ.get('DB_HOST', 'localhost')
            db_user = os.environ.get('DB_USER', 'root')
            db_password = os.environ.get('DB_PASS', 'gowrish005')
            db_name = os.environ.get('DB_NAME', 'DBMS')
            db_port = int(os.environ.get('DB_PORT', 3306))

            connection = mysql.connector.connect(
                host=db_host,
                port=db_port,
                database=db_name,
                user=db_user,
                password=db_password
            )
            if connection.is_connected():
                return connection
        except Error as e:
            messagebox.showerror("Database Error", f"Unable to connect to database:\n{e}")
        return None

    @staticmethod
    def close_connection(connection):
        """Safely close database connection"""
        if connection and connection.is_connected():
            connection.close()