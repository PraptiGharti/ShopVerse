
from app.models.database import get_db_connection

connection = get_db_connection()

if connection:
    print("Successfully connected to ShopVerse database!")

    connection.close()
else:
    print("Could not connect to the database.")
