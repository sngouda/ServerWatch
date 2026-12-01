
import os
import psycopg2


def get_db_connection():

    # Read password from Docker secret file if available.
    # Otherwise, read it from an environment variable.
    password_file = os.getenv("DB_PASSWORD_FILE")

    if password_file:
        with open(password_file, "r") as file:
            db_password = file.read().strip()
    else:
        db_password = os.environ["DB_PASSWORD"]

    connection = psycopg2.connect(
        host=os.getenv("DB_HOST", "localhost"),
        database=os.getenv("DB_NAME", "serverwatch"),
        user=os.getenv("DB_USER", "serverwatch_user"),
        password=db_password,
        port=os.getenv("DB_PORT", "5432")
    )

    return connection

