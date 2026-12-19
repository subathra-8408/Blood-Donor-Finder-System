
import mysql.connector
import os
from dotenv import load_dotenv
from mysql.connector import Error

load_dotenv()

def get_db_connection():
    try:
        connection = mysql.connector.connect(
            host=os.getenv("DB_HOST"),
            user=os.getenv("DB_USER"),
            password=os.getenv("DB_PASSWORD"),
            database=os.getenv("DB_NAME")
        )

        if connection.is_connected():
            return connection

    except Error as e:
        print("Database Connection Error:", e)

    return None


if __name__ == "__main__":
    db = get_db_connection()

    if db:
        print("MySQL Database Connected Successfully!")
        db.close()
    else:
        print("Database Connection Failed!")
