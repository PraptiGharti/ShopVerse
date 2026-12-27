from flask import Blueprint, render_template, session, redirect, url_for, flash, request
from app.models.product_model import ProductModel
from app.models.order_model import OrderModel
from app.models.user_model import UserModel
admin_bp = Blueprint("admin", __name__, url_prefix="/admin")


@admin_bp.route("/")
def dashboard():

    if "user_id" not in session:
        flash("Please log in first.", "error")
        return redirect(url_for("auth.login"))

    if session.get("user_role") != "admin":
        flash("You are not authorized to access this page.", "error")
        return redirect(url_for("product.home"))

    total_products = ProductModel.get_total_products()
    total_customers = UserModel.get_total_customers()
    total_orders = OrderModel.get_total_orders()
    total_revenue = OrderModel.get_total_revenue()
    low_stock_products = ProductModel.get_low_stock_products()
    pending_orders = OrderModel.get_pending_orders()
    recent_orders = OrderModel.get_recent_orders()

    return render_template(
        "admin/dashboard.html",
        total_products=total_products,
        total_customers=total_customers,
        total_orders=total_orders,
        total_revenue=total_revenue,
        low_stock_products=low_stock_products,
        pending_orders=pending_orders,
        recent_orders=recent_orders
    )

@admin_bp.route("/products")
def manage_products():

    if "user_id" not in session:
        flash("Please log in first.", "error")
        return redirect(url_for("auth.login"))

    if session.get("user_role") != "admin":
        flash("You are not authorized to access this page.", "error")
        return redirect(url_for("product.home"))

    products = ProductModel.get_all_products()

    return render_template(
        "admin/products.html",
        products=products
    )
@admin_bp.route("/orders")
def manage_orders():
    if "user_id" not in session:
        flash("Please log in first.", "error")
        return redirect(url_for("auth.login"))

    if session.get("user_role") != "admin":
        flash("You are not authorized to access this page.", "error")
        return redirect(url_for("product.home"))

    orders = OrderModel.get_all_orders()

    return render_template(
        "admin/orders.html",
        orders=orders
    )


@admin_bp.route("/orders/update-status/<int:order_id>", methods=["POST"])
def update_order_status(order_id):

    if "user_id" not in session:
        flash("Please log in first.", "error")
        return redirect(url_for("auth.login"))

    if session.get("user_role") != "admin":
        flash("You are not authorized to access this page.", "error")
        return redirect(url_for("product.home"))

    new_status = request.form.get("order_status")

    success = OrderModel.update_order_status(
        order_id,
        new_status
    )

    if success:
        flash("Order status updated successfully!", "success")
    else:
        flash("Could not update order status.", "error")

    return redirect(url_for("admin.manage_orders"))


@admin_bp.route("/orders/<int:order_id>")
def order_details(order_id):

    if "user_id" not in session:
        flash("Please log in first.", "error")
        return redirect(url_for("auth.login"))

    if session.get("user_role") != "admin":
        flash("You are not authorized to access this page.", "error")
        return redirect(url_for("product.home"))

    result = OrderModel.get_order_details_for_admin(order_id)

    if result is None:
        flash("Order not found.", "error")
        return redirect(url_for("admin.manage_orders"))

    return render_template(
        "admin/order_details.html",
        order=result["order"],
        items=result["items"]
    )


@admin_bp.route("/customers")
def manage_customers():

    if "user_id" not in session:
        flash("Please log in first.", "error")
        return redirect(url_for("auth.login"))

    if session.get("user_role") != "admin":
        flash("You are not authorized to access this page.", "error")
        return redirect(url_for("product.home"))

    customers = UserModel.get_all_customers()

    return render_template(
        "admin/customers.html",
        customers=customers
    )

@admin_bp.route("/revenue")
def revenue_details():

    if "user_id" not in session:
        flash("Please log in first.", "error")
        return redirect(url_for("auth.login"))

    if session.get("user_role") != "admin":
        flash("You are not authorized to access this page.", "error")
        return redirect(url_for("product.home"))

    revenue_orders = OrderModel.get_revenue_details()

    total_revenue = OrderModel.get_total_revenue()

    revenue_summary = OrderModel.get_revenue_summary()

    revenue_trend = OrderModel.get_daily_revenue_trend()

    return render_template(
        "admin/revenue.html",
        revenue_orders=revenue_orders,
        total_revenue=total_revenue,
        revenue_summary=revenue_summary,
        revenue_trend=revenue_trend
    )


@admin_bp.route("/products/add", methods=["GET", "POST"])
def add_product():

    if "user_id" not in session:
        flash("Please log in first.", "error")
        return redirect(url_for("auth.login"))

    if session.get("user_role") != "admin":
        flash("You are not authorized to access this page.", "error")
        return redirect(url_for("product.home"))

    categories = ProductModel.get_all_categories()

    if request.method == "POST":
        product_name = request.form.get("product_name")
        description = request.form.get("description")
        price = request.form.get("price")
        stock = request.form.get("stock")
        image_url = request.form.get("image_url")
        category_id = request.form.get("category_id")

        if not product_name or not price or not category_id:
            flash("Please fill in all required fields.", "error")
            return render_template(
                "admin/add_product.html",
                categories=categories
            )

        success = ProductModel.add_product(
            product_name,
            description,
            price,
            stock,
            image_url,
            category_id
        )

        if success:
            flash("Product added successfully!", "success")
            return redirect(url_for("admin.manage_products"))

        flash("Could not add product. Please try again.", "error")

    return render_template(
        "admin/add_product.html",
        categories=categories
    )

@admin_bp.route("/products/edit/<int:product_id>", methods=["GET", "POST"])
def edit_product(product_id):

    if "user_id" not in session:
        flash("Please log in first.", "error")
        return redirect(url_for("auth.login"))

    if session.get("user_role") != "admin":
        flash("You are not authorized to access this page.", "error")
        return redirect(url_for("product.home"))

    product = ProductModel.get_product_by_id(product_id)
    categories = ProductModel.get_all_categories()

    if product is None:
        flash("Product not found.", "error")
        return redirect(url_for("admin.manage_products"))

    if request.method == "POST":
        product_name = request.form.get("product_name")
        description = request.form.get("description")
        price = request.form.get("price")
        stock = request.form.get("stock")
        image_url = request.form.get("image_url")
        category_id = request.form.get("category_id")

        if not product_name or not price or not category_id:
            flash("Please fill in all required fields.", "error")
        else:
            success = ProductModel.update_product(
                product_id,
                product_name,
                description,
                price,
                stock,
                image_url,
                category_id
            )

            if success:
                flash("Product updated successfully!", "success")
                return redirect(url_for("admin.manage_products"))

            flash("Could not update product.", "error")

    return render_template(
        "admin/edit_product.html",
        product=product,
        categories=categories
    )

@admin_bp.route("/products/delete/<int:product_id>", methods=["POST"])
def delete_product(product_id):

    if "user_id" not in session:
        flash("Please log in first.", "error")
        return redirect(url_for("auth.login"))

    if session.get("user_role") != "admin":
        flash("You are not authorized to access this page.", "error")
        return redirect(url_for("product.home"))

    success = ProductModel.delete_product(product_id)

    if success:
        flash("Product deleted successfully!", "success")
    else:
        flash("Could not delete product.", "error")

    return redirect(url_for("admin.manage_products"))