
from backend.database.connection import get_db_connection

try:
    connection = get_db_connection()

    print("PostgreSQL connected successfully!")

    cursor = connection.cursor()
    cursor.execute("SELECT current_database();")

    result = cursor.fetchone()

    print("Connected database:", result[0])

    cursor.close()
    connection.close()

except Exception as e:
    print("Database connection failed:", e)
