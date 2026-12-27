
from app.models.database import get_db_connection
from werkzeug.security import generate_password_hash, check_password_hash


class UserModel:

    @staticmethod
    def create_user(full_name, email, password, phone=None):
        connection = get_db_connection()

        if connection is None:
            return False

        try:
            password_hash = generate_password_hash(password)

            with connection.cursor() as cursor:
                query = """
                    INSERT INTO users
                    (full_name, email, password_hash, phone)
                    VALUES (%s, %s, %s, %s)
                """

                cursor.execute(
                    query,
                    (full_name, email, password_hash, phone)
                )

            return True

        except Exception as error:
            print("Error creating user:", error)
            return False

        finally:
            connection.close()

    @staticmethod
    def get_user_by_email(email):
        connection = get_db_connection()

        if connection is None:
            return None

        try:
            with connection.cursor() as cursor:
                query = """
                    SELECT *
                    FROM users
                    WHERE email = %s
                """

                cursor.execute(query, (email,))
                user = cursor.fetchone()

            return user

        except Exception as error:
            print("Error finding user:", error)
            return None

        finally:
            connection.close()

    @staticmethod
    def verify_password(password, password_hash):
        return check_password_hash(password_hash, password)

    
    @staticmethod
    def get_all_customers():
        connection = get_db_connection()

        if connection is None:
            return []

        try:
            with connection.cursor() as cursor:
                query = """
                    SELECT
                        u.user_id,
                        u.full_name,
                        u.email,
                        u.phone,
                        u.role,
                        u.created_at,
                        COUNT(o.order_id) AS total_orders
                    FROM users u
                    LEFT JOIN orders o
                    ON u.user_id = o.user_id
                    WHERE u.role = 'customer'
                    GROUP BY
                        u.user_id,
                        u.full_name,
                        u.email,
                        u.phone,
                        u.role,
                        u.created_at
                    ORDER BY u.created_at DESC
                """

                cursor.execute(query)
                customers = cursor.fetchall()

            return customers

        except Exception as error:
            print("Error fetching customers:", error)
            return []

        finally:
            connection.close()

    @staticmethod
    def get_total_customers():
        connection = get_db_connection()

        if connection is None:
            return 0

        try:
            with connection.cursor() as cursor:
                cursor.execute("""
                    SELECT COUNT(*) AS total
                    FROM users
                    WHERE role = 'customer'
                """)
                result = cursor.fetchone()

            return result["total"]

        except Exception as error:
            print("Error counting customers:", error)
            return 0

        finally:
            connection.close()

