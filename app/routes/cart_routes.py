
from flask import Blueprint, request, redirect, url_for, session, flash, render_template

from app.models.cart_model import CartModel
from app.models.order_model import OrderModel


cart_bp = Blueprint("cart", __name__, url_prefix="/cart")


@cart_bp.route("/add/<int:product_id>", methods=["POST"])
def add_to_cart(product_id):

    # Only logged-in users can add products
    if "user_id" not in session:
        flash("Please log in to add products to your cart.", "error")
        return redirect(url_for("auth.login"))

    success = CartModel.add_to_cart(
        session["user_id"],
        product_id
    )

    if success:
        flash("Product added to your cart!", "success")
    else:
        flash("Could not add product to cart.", "error")

    return redirect(url_for("product.home"))


@cart_bp.route("/")
def view_cart():

    if "user_id" not in session:
        flash("Please log in to view your cart.", "error")
        return redirect(url_for("auth.login"))

    cart_items = CartModel.get_cart_items(
        session["user_id"]
    )

    total = sum(
        float(item["price"]) * item["quantity"]
        for item in cart_items
    )

    return render_template(
        "cart.html",
        cart_items=cart_items,
        total=total
    )

@cart_bp.route("/checkout", methods=["GET", "POST"])
def checkout():

    if "user_id" not in session:
        flash("Please log in before checkout.", "error")
        return redirect(url_for("auth.login"))

    user_id = session["user_id"]

    cart_items = CartModel.get_cart_items(user_id)

    if not cart_items:
        flash("Your cart is empty.", "error")
        return redirect(url_for("cart.view_cart"))

    # Display checkout page
    if request.method == "GET":
        return render_template("checkout.html")

    # Get delivery information
    full_name = request.form.get("full_name", "").strip()
    phone = request.form.get("phone", "").strip()
    delivery_address = request.form.get(
        "delivery_address", ""
    ).strip()

    if not full_name or not phone or not delivery_address:
        flash("Please complete all delivery information.", "error")
        return render_template("checkout.html")

    # Save the order
    order_id = OrderModel.place_order(
        user_id,
        full_name,
        phone,
        delivery_address,
        cart_items
    )

    if order_id:
      return render_template(
        "order_confirmation.html",
        order_id=order_id
    )

    flash("Something went wrong while placing your order.", "error")
    return render_template("checkout.html")

@cart_bp.route("/update/<int:cart_item_id>", methods=["POST"])
def update_cart(cart_item_id):

    if "user_id" not in session:
        return redirect(url_for("auth.login"))

    quantity = request.form.get("quantity", type=int)

    if quantity is None or quantity < 1:
        flash("Quantity must be at least 1.", "error")
        return redirect(url_for("cart.view_cart"))

    success = CartModel.update_quantity(
        session["user_id"],
        cart_item_id,
        quantity
    )

    if success:
        flash("Cart quantity updated!", "success")
    else:
        flash("Could not update cart quantity.", "error")

    return redirect(url_for("cart.view_cart"))


@cart_bp.route("/remove/<int:cart_item_id>", methods=["POST"])
def remove_cart(cart_item_id):

    if "user_id" not in session:
        return redirect(url_for("auth.login"))

    success = CartModel.remove_from_cart(
        session["user_id"],
        cart_item_id
    )

    if success:
        flash("Product removed from cart.", "success")
    else:
        flash("Could not remove product.", "error")

    return redirect(url_for("cart.view_cart"))
