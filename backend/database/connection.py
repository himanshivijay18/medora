
import os
import psycopg2


def get_db_connection():

    db_password = os.getenv("MEDORA_DB_PASSWORD")

    if not db_password:
        raise ValueError("MEDORA_DB_PASSWORD environment variable is not set")

    connection = psycopg2.connect(
        host="localhost",
        database="medora_db",
        user="postgres",
        password=db_password,
        port="5432"
    )

    return connection
