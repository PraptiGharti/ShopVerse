
from app.models.database import get_db_connection


class CartModel:

    @staticmethod
    def add_to_cart(user_id, product_id):
        connection = get_db_connection()

        if connection is None:
           return False

        try:
           with connection.cursor() as cursor:

                # Check available product stock
                cursor.execute(
                   """
                   SELECT stock
                   FROM products
                   WHERE product_id = %s
                   """,
                (product_id,)
                )

                product = cursor.fetchone()

                if product is None or product["stock"] <= 0:
                   return False

                # Check whether the product is already in the cart
                cursor.execute(
                   """
                   SELECT cart_item_id, quantity
                   FROM cart_items
                   WHERE user_id = %s AND product_id = %s
                   """,
                   (user_id, product_id)
                )

                item = cursor.fetchone()

                if item:

                   # Prevent quantity from exceeding available stock
                   if item["quantity"] >= product["stock"]:
                    return False

                   cursor.execute(
                    """
                    UPDATE cart_items
                    SET quantity = quantity + 1
                    WHERE cart_item_id = %s
                    """,
                    (item["cart_item_id"],)
                )

                else:

                   # Insert new cart item
                   cursor.execute(
                    """
                    INSERT INTO cart_items
                    (user_id, product_id, quantity)
                    VALUES (%s, %s, 1)
                    """,
                    (user_id, product_id)
                )

                return True

        except Exception as error:
                print("Error adding product to cart:", error)
                return False

        finally:
                connection.close()
    @staticmethod
    def get_cart_count(user_id):
      connection = get_db_connection()

      if connection is None:
        return 0

      try:
        with connection.cursor() as cursor:
            query = """
                SELECT COALESCE(SUM(quantity), 0) AS total
                FROM cart_items
                WHERE user_id = %s
            """

            cursor.execute(query, (user_id,))
            result = cursor.fetchone()

        return result["total"]

      except Exception as error:
        print("Error counting cart items:", error)
        return 0

      finally:
        connection.close()

    @staticmethod
    def get_cart_items(user_id):
        connection = get_db_connection()

        if connection is None:
            return []

        try:
            with connection.cursor() as cursor:
                query = """
                    SELECT
                        ci.cart_item_id,
                        ci.quantity,
                        p.product_id,
                        p.product_name,
                        p.price,
                        p.image_url
                    FROM cart_items ci
                    JOIN products p
                    ON ci.product_id = p.product_id
                    WHERE ci.user_id = %s
                """

                cursor.execute(query, (user_id,))
                items = cursor.fetchall()

            return items

        except Exception as error:
            print("Error fetching cart items:", error)
            return []

        finally:
            connection.close()

    
    @staticmethod
    def update_quantity(user_id, cart_item_id, quantity):
      connection = get_db_connection()

      if connection is None:
        return False

      try:
        with connection.cursor() as cursor:

            # Check available stock
            cursor.execute(
                """
                SELECT p.stock
                FROM cart_items ci
                JOIN products p
                ON ci.product_id = p.product_id
                WHERE ci.cart_item_id = %s
                AND ci.user_id = %s
                """,
                (cart_item_id, user_id)
            )

            product = cursor.fetchone()

            if product is None:
                return False

            # Prevent invalid quantities
            if quantity < 1 or quantity > product["stock"]:
                return False

            # Update cart quantity
            cursor.execute(
                """
                UPDATE cart_items
                SET quantity = %s
                WHERE cart_item_id = %s
                AND user_id = %s
                """,
                (quantity, cart_item_id, user_id)
            )

        return True

      except Exception as error:
        print("Error updating cart quantity:", error)
        return False

      finally:
        connection.close()
        
    @staticmethod
    def remove_from_cart(user_id, cart_item_id):
        connection = get_db_connection()

        if connection is None:
            return False

        try:
            with connection.cursor() as cursor:
                query = """
                    DELETE FROM cart_items
                    WHERE cart_item_id = %s
                    AND user_id = %s
                """

                cursor.execute(
                    query,
                    (cart_item_id, user_id)
                )

            return True

        except Exception as error:
            print("Error removing cart item:", error)
            return False

        finally:
            connection.close()


