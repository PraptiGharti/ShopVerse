
from app.models.database import get_db_connection


class OrderModel:

    @staticmethod
    def place_order(user_id, full_name, phone, delivery_address, cart_items):
        connection = get_db_connection()

        if connection is None:
            return False

        try:
            connection.begin()

            with connection.cursor() as cursor:

                total_amount = sum(
                    item["price"] * item["quantity"]
                    for item in cart_items
                )

                # Insert the main order
                cursor.execute(
                    """
                    INSERT INTO orders
                    (user_id, full_name, phone, delivery_address,
                     total_amount, payment_method)
                    VALUES (%s, %s, %s, %s, %s, %s)
                    """,
                    (
                        user_id,
                        full_name,
                        phone,
                        delivery_address,
                        total_amount,
                        "Cash on Delivery"
                    )
                )

                order_id = cursor.lastrowid

                # Insert individual order items
                for item in cart_items:
                # Check and reduce product stock
                
                    cursor.execute(
                        """
                        SELECT stock
                        FROM products
                        WHERE product_id = %s
                        FOR UPDATE
                        """,
                        (item["product_id"],)
                    )

                    product = cursor.fetchone()

                    if product is None:
                        raise Exception(
                            f"Product {item['product_id']} not found."
                        )

                    if product["stock"] < item["quantity"]:
                        raise Exception(
                            f"Not enough stock for {item['product_name']}."
                        )

                    cursor.execute(
                        """
                        UPDATE products
                        SET stock = stock - %s
                        WHERE product_id = %s
                        """,
                        (
                            item["quantity"],
                            item["product_id"]
                        )
                    )
                    cursor.execute(
                        """
                        INSERT INTO order_items
                        (order_id, product_id, product_name,
                         unit_price, quantity)
                        VALUES (%s, %s, %s, %s, %s)
                        """,
                        (
                            order_id,
                            item["product_id"],
                            item["product_name"],
                            item["price"],
                            item["quantity"]
                        )
                    )

                # Clear the customer's cart
                cursor.execute(
                    "DELETE FROM cart_items WHERE user_id = %s",
                    (user_id,)
                )

            connection.commit()
            return order_id

        except Exception as error:
            connection.rollback()
            print("Error placing order:", error)
            return False

        finally:
            connection.close()

    @staticmethod
    def get_user_orders(user_id):
        connection = get_db_connection()

        if connection is None:
            return []

        try:
            with connection.cursor() as cursor:
                query = """
                    SELECT
                        order_id,
                        total_amount,
                        payment_method,
                        order_status,
                        created_at
                    FROM orders
                    WHERE user_id = %s
                    ORDER BY created_at DESC
                """

                cursor.execute(query, (user_id,))
                orders = cursor.fetchall()

            return orders

        except Exception as error:
            print("Error fetching orders:", error)
            return []

        finally:
            connection.close()

    
    @staticmethod
    def get_order_details(order_id, user_id):
        connection = get_db_connection()

        if connection is None:
            return None

        try:
            with connection.cursor() as cursor:

                # Get order information
                cursor.execute(
                    """
                    SELECT *
                    FROM orders
                    WHERE order_id = %s AND user_id = %s
                    """,
                    (order_id, user_id)
                )

                order = cursor.fetchone()

                if order is None:
                    return None

                # Get purchased products
                cursor.execute(
                    """
                    SELECT
                        oi.product_name,
                        oi.unit_price,
                        oi.quantity,
                        p.image_url
                    FROM order_items oi
                    LEFT JOIN products p
                    ON oi.product_id = p.product_id
                    WHERE oi.order_id = %s
                    """,
                    (order_id,)
                )

                items = cursor.fetchall()

            return {
                "order": order,
                "items": items
            }

        except Exception as error:
            print("Error fetching order details:", error)
            return None

        finally:
            connection.close()

    @staticmethod
    def get_all_orders():
        connection = get_db_connection()

        if connection is None:
            return []

        try:
            with connection.cursor() as cursor:
                query = """
                    SELECT
                        o.order_id,
                        o.user_id,
                        o.full_name,
                        o.phone,
                        o.delivery_address,
                        o.total_amount,
                        o.payment_method,
                        o.order_status,
                        o.created_at,
                        u.email
                    FROM orders o
                    JOIN users u
                    ON o.user_id = u.user_id
                    ORDER BY o.created_at DESC
                """

                cursor.execute(query)
                orders = cursor.fetchall()

            return orders

        except Exception as error:
            print("Error fetching all orders:", error)
            return []

        finally:
            connection.close()

    
    @staticmethod
    def update_order_status(order_id, new_status):
        allowed_statuses = [
            "Pending",
            "Processing",
            "Shipped",
            "Delivered",
            "Cancelled"
        ]

        if new_status not in allowed_statuses:
            return False

        connection = get_db_connection()

        if connection is None:
            return False

        try:
            with connection.cursor() as cursor:
                query = """
                    UPDATE orders
                    SET order_status = %s
                    WHERE order_id = %s
                """

                cursor.execute(query, (new_status, order_id))

            return cursor.rowcount > 0

        except Exception as error:
            print("Error updating order status:", error)
            return False

        finally:
            connection.close()

    
    @staticmethod
    def get_order_details_for_admin(order_id):
        connection = get_db_connection()

        if connection is None:
            return None

        try:
            with connection.cursor() as cursor:

                # Get order and customer information
                cursor.execute(
                    """
                    SELECT
                        o.*,
                        u.email
                    FROM orders o
                    JOIN users u
                    ON o.user_id = u.user_id
                    WHERE o.order_id = %s
                    """,
                    (order_id,)
                )

                order = cursor.fetchone()

                if order is None:
                    return None

                # Get products included in the order
                cursor.execute(
                    """
                    SELECT
                        oi.order_item_id,
                        oi.product_id,
                        oi.product_name,
                        oi.unit_price,
                        oi.quantity,
                        p.image_url
                    FROM order_items oi
                    LEFT JOIN products p
                    ON oi.product_id = p.product_id
                    WHERE oi.order_id = %s
                    """,
                    (order_id,)
                )

                items = cursor.fetchall()

            return {
                "order": order,
                "items": items
            }

        except Exception as error:
            print("Error fetching admin order details:", error)
            return None

        finally:
            connection.close()

    @staticmethod
    def get_total_orders():
        connection = get_db_connection()

        if connection is None:
            return 0

        try:
            with connection.cursor() as cursor:
                cursor.execute("""
                    SELECT COUNT(*) AS total
                    FROM orders
                """)
                result = cursor.fetchone()

            return result["total"]

        except Exception as error:
            print("Error counting orders:", error)
            return 0

        finally:
            connection.close()

    @staticmethod
    def get_total_revenue():
        connection = get_db_connection()

        if connection is None:
            return 0

        try:
            with connection.cursor() as cursor:
                cursor.execute("""
                    SELECT COALESCE(SUM(total_amount), 0) AS total
                    FROM orders
                    WHERE order_status != 'Cancelled'
                """)
                result = cursor.fetchone()

            return result["total"]

        except Exception as error:
            print("Error calculating revenue:", error)
            return 0

        finally:
            connection.close()

    @staticmethod
    def get_revenue_details():
        connection = get_db_connection()

        if connection is None:
            return []

        try:
            with connection.cursor() as cursor:
                query = """
                    SELECT
                        o.order_id,
                        o.full_name,
                        o.total_amount,
                        o.payment_method,
                        o.order_status,
                        o.created_at
                    FROM orders o
                    WHERE o.order_status != 'Cancelled'
                    ORDER BY o.created_at DESC
                """

                cursor.execute(query)
                orders = cursor.fetchall()

            return orders

        except Exception as error:
            print("Error fetching revenue details:", error)
            return []

        finally:
            connection.close()

    @staticmethod
    def get_revenue_summary():
        connection = get_db_connection()

        if connection is None:
            return {
                "daily_revenue": 0,
                "weekly_revenue": 0,
                "monthly_revenue": 0,
                "average_order_value": 0
            }

        try:
            with connection.cursor() as cursor:
                cursor.execute("""
                    SELECT
                        COALESCE(SUM(
                            CASE
                                WHEN DATE(created_at) = CURDATE()
                                THEN total_amount ELSE 0
                            END
                        ), 0) AS daily_revenue,

                        COALESCE(SUM(
                            CASE
                                WHEN YEARWEEK(created_at, 1) =
                                     YEARWEEK(CURDATE(), 1)
                                THEN total_amount ELSE 0
                            END
                        ), 0) AS weekly_revenue,

                        COALESCE(SUM(
                            CASE
                                WHEN YEAR(created_at) = YEAR(CURDATE())
                                AND MONTH(created_at) = MONTH(CURDATE())
                                THEN total_amount ELSE 0
                            END
                        ), 0) AS monthly_revenue,

                        COALESCE(AVG(total_amount), 0)
                        AS average_order_value

                    FROM orders
                    WHERE order_status != 'Cancelled'
                """)

                result = cursor.fetchone()

            return result

        except Exception as error:
            print("Error fetching revenue summary:", error)
            return {
                "daily_revenue": 0,
                "weekly_revenue": 0,
                "monthly_revenue": 0,
                "average_order_value": 0
            }

        finally:
            connection.close()

    @staticmethod
    def get_daily_revenue_trend():
        connection = get_db_connection()

        if connection is None:
            return []

        try:
            with connection.cursor() as cursor:
                cursor.execute("""
                    SELECT
                        dates.revenue_date,
                        COALESCE(SUM(orders.total_amount), 0)
                        AS daily_revenue

                    FROM (
                        SELECT CURDATE() - INTERVAL 6 DAY AS revenue_date
                        UNION ALL
                        SELECT CURDATE() - INTERVAL 5 DAY
                        UNION ALL
                        SELECT CURDATE() - INTERVAL 4 DAY
                        UNION ALL
                        SELECT CURDATE() - INTERVAL 3 DAY
                        UNION ALL
                        SELECT CURDATE() - INTERVAL 2 DAY
                        UNION ALL
                        SELECT CURDATE() - INTERVAL 1 DAY
                        UNION ALL
                        SELECT CURDATE()
                    ) AS dates

                    LEFT JOIN orders
                        ON DATE(orders.created_at) = dates.revenue_date
                        AND orders.order_status != 'Cancelled'

                    GROUP BY dates.revenue_date
                    ORDER BY dates.revenue_date ASC
                """)

                results = cursor.fetchall()

            return results

        except Exception as error:
            print("Error fetching revenue trend:", error)
            return []

        finally:
            connection.close()

    @staticmethod
    def get_pending_orders():
        connection = get_db_connection()

        if connection is None:
            return []

        try:
            with connection.cursor() as cursor:
                cursor.execute("""
                    SELECT
                        order_id,
                        full_name,
                        total_amount,
                        created_at
                    FROM orders
                    WHERE order_status = 'Pending'
                    ORDER BY created_at DESC
                    LIMIT 5
                """)

                orders = cursor.fetchall()

            return orders

        except Exception as error:
            print("Error fetching pending orders:", error)
            return []

        finally:
            connection.close()

    @staticmethod
    def get_recent_orders():
        connection = get_db_connection()

        if connection is None:
            return []

        try:
            with connection.cursor() as cursor:
                cursor.execute("""
                    SELECT
                        order_id,
                        full_name,
                        total_amount,
                        order_status,
                        created_at
                    FROM orders
                    ORDER BY created_at DESC
                    LIMIT 5
                """)

                orders = cursor.fetchall()

            return orders

        except Exception as error:
            print("Error fetching recent orders:", error)
            return []

        finally:
            connection.close()