
from app.models.database import get_db_connection


class ProductModel:

    @staticmethod
    def get_all_products():
        connection = get_db_connection()

        if connection is None:
            return []

        try:
            with connection.cursor() as cursor:
                query = """
                    SELECT
                        p.product_id,
                        p.product_name,
                        p.description,
                        p.price,
                        p.stock,
                        p.image_url,
                        c.category_name
                    FROM products p
                    LEFT JOIN categories c
                    ON p.category_id = c.category_id
                    ORDER BY p.created_at DESC
                """

                cursor.execute(query)
                products = cursor.fetchall()

            return products

        except Exception as error:
            print("Error fetching products:", error)
            return []

        finally:
            connection.close()

    @staticmethod
    def add_product(
        product_name,
        description,
        price,
        stock,
        image_url,
        category_id
    ):
        connection = get_db_connection()

        if connection is None:
            return False

        try:
            with connection.cursor() as cursor:
                query = """
                    INSERT INTO products
                    (
                        product_name,
                        description,
                        price,
                        stock,
                        image_url,
                        category_id
                    )
                    VALUES (%s, %s, %s, %s, %s, %s)
                """

                cursor.execute(
                    query,
                    (
                        product_name,
                        description,
                        price,
                        stock,
                        image_url,
                        category_id
                    )
                )

            return True

        except Exception as error:
            print("Error adding product:", error)
            return False

        finally:
            connection.close()

    @staticmethod
    def get_all_categories():
        connection = get_db_connection()

        if connection is None:
            return []

        try:
            with connection.cursor() as cursor:
                query = """
                    SELECT category_id, category_name
                    FROM categories
                    ORDER BY category_name
                """

                cursor.execute(query)
                categories = cursor.fetchall()

            return categories

        except Exception as error:
            print("Error fetching categories:", error)
            return []

        finally:
            connection.close()

    @staticmethod
    def update_product(
        product_id,
        product_name,
        description,
        price,
        stock,
        image_url,
        category_id
    ):
        connection = get_db_connection()

        if connection is None:
            return False

        try:
            with connection.cursor() as cursor:
                query = """
                    UPDATE products
                    SET
                        product_name = %s,
                        description = %s,
                        price = %s,
                        stock = %s,
                        image_url = %s,
                        category_id = %s
                    WHERE product_id = %s
                """

                cursor.execute(
                    query,
                    (
                        product_name,
                        description,
                        price,
                        stock,
                        image_url,
                        category_id,
                        product_id
                    )
                )

            return True

        except Exception as error:
            print("Error updating product:", error)
            return False

        finally:
            connection.close()

    @staticmethod
    def get_product_by_id(product_id):
        connection = get_db_connection()

        if connection is None:
            return None

        try:
            with connection.cursor() as cursor:
                query = """
                    SELECT
                        p.product_id,
                        p.product_name,
                        p.description,
                        p.price,
                        p.stock,
                        p.image_url,
                        p.category_id,
                        c.category_name
                    FROM products p
                    LEFT JOIN categories c
                    ON p.category_id = c.category_id
                    WHERE p.product_id = %s
                """

                cursor.execute(query, (product_id,))
                product = cursor.fetchone()

            return product

        except Exception as error:
            print("Error fetching product:", error)
            return None

        finally:
            connection.close()

    @staticmethod
    def delete_product(product_id):
        connection = get_db_connection()

        if connection is None:
            return False

        try:
            with connection.cursor() as cursor:
                query = """
                    DELETE FROM products
                    WHERE product_id = %s
                """

                cursor.execute(query, (product_id,))

                return cursor.rowcount > 0

        except Exception as error:
            print("Error deleting product:", error)
            return False

        finally:
            connection.close()

    @staticmethod
    def get_total_products():
        connection = get_db_connection()

        if connection is None:
            return 0

        try:
            with connection.cursor() as cursor:
                cursor.execute("SELECT COUNT(*) AS total FROM products")
                result = cursor.fetchone()

            return result["total"]

        except Exception as error:
            print("Error counting products:", error)
            return 0

        finally:
            connection.close()

    @staticmethod
    def get_low_stock_products():
        connection = get_db_connection()

        if connection is None:
            return []

        try:
            with connection.cursor() as cursor:
                cursor.execute("""
                    SELECT
                        product_id,
                        product_name,
                        stock
                    FROM products
                    WHERE stock <= 5
                    ORDER BY stock ASC
                """)

                products = cursor.fetchall()

            return products

        except Exception as error:
            print("Error fetching low-stock products:", error)
            return []

        finally:
            connection.close()
