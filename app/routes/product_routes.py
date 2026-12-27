
from flask import Blueprint, render_template, session
from app.models.product_model import ProductModel
from app.models.cart_model import CartModel

product_bp = Blueprint("product", __name__)


@product_bp.route("/")
def home():
    products = ProductModel.get_all_products()

    cart_count = 0

    if "user_id" in session:
        cart_count = CartModel.get_cart_count(
            session["user_id"]
        )

    return render_template(
        "home.html",
        products=products,
        cart_count=cart_count
    )
