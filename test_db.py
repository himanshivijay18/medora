
import psycopg2
import os

db_password = os.getenv("MEDORA_DB_PASSWORD")

if not db_password:
    raise ValueError("Please set the MEDORA_DB_PASSWORD environment variable.")

try:
    conn = psycopg2.connect(
        host="localhost",
        database="medora_db",
        user="postgres",
        password=db_password,
        port="5432"
    )

    print("Database connected successfully!")
    conn.close()

except Exception as e:
    print("Error:", e)
