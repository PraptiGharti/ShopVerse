
from flask import (
    Blueprint,
    render_template,
    request,
    redirect,
    url_for,
    session,
    flash
)

from app.controllers.auth_controller import AuthController
from app.models.user_model import UserModel
from app.models.order_model import OrderModel


auth_bp = Blueprint("auth", __name__)


@auth_bp.route("/register", methods=["GET", "POST"])
def register():

    if request.method == "POST":

        full_name = request.form.get("full_name", "").strip()
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        phone = request.form.get("phone", "").strip() or None

        success, message = AuthController.register(
            full_name,
            email,
            password,
            phone
        )

        if success:
            flash(message, "success")
            return redirect(url_for("auth.login"))

        flash(message, "error")

    return render_template("register.html")


@auth_bp.route("/login", methods=["GET", "POST"])
def login():

    if request.method == "POST":

        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")

        user = UserModel.get_user_by_email(email)

        if user and UserModel.verify_password(
            password,
            user["password_hash"]
        ):

            session.clear()
            session["user_id"] = user["user_id"]
            session["user_name"] = user["full_name"]
            session["user_role"] = user["role"]
            session["user_email"] = user["email"]

            flash("Login successful!", "success")

            if user["role"] == "admin":
               return redirect(url_for("admin.dashboard"))

            return redirect(url_for("product.home"))
        flash("Invalid email or password.", "error")

    return render_template("login.html")


@auth_bp.route("/account")
def account():

    if "user_id" not in session:
        flash("Please log in to access your account.", "error")
        return redirect(url_for("auth.login"))

    user = UserModel.get_user_by_email(
        session["user_email"]
    )

    orders = OrderModel.get_user_orders(
        session["user_id"]
    )

    return render_template(
        "account.html",
        user=user,
        orders=orders
    )

@auth_bp.route("/orders/<int:order_id>")
def order_details(order_id):

    if "user_id" not in session:
        flash("Please log in to view your order.", "error")
        return redirect(url_for("auth.login"))

    result = OrderModel.get_order_details(
        order_id,
        session["user_id"]
    )

    if result is None:
        flash("Order not found.", "error")
        return redirect(url_for("auth.account"))

    return render_template(
        "order_details.html",
        order=result["order"],
        items=result["items"]
    )
@auth_bp.route("/logout")
def logout():

    session.clear()

    flash("You have logged out successfully.", "success")

    return redirect(url_for("product.home"))
