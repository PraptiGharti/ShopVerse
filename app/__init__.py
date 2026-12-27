
from flask import Flask

from app.routes.product_routes import product_bp
from app.routes.auth_routes import auth_bp
from app.routes.cart_routes import cart_bp
from app.routes.admin_routes import admin_bp
from app.routes.chatbot_routes import chatbot_bp


def create_app():

    app = Flask(__name__)

    app.config.from_object("config.Config")

    app.register_blueprint(product_bp)
    app.register_blueprint(auth_bp)
    app.register_blueprint(cart_bp)
    app.register_blueprint(admin_bp)
    app.register_blueprint(chatbot_bp)

    return app
