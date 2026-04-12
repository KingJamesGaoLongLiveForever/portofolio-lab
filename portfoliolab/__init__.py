from flask import Flask

from config import Config
from portfoliolab.auth.routes import register_auth_routes
from portfoliolab.auth.user import User
from portfoliolab.common.filters import register_template_filters
from portfoliolab.extensions import login_manager
from portfoliolab.repositories import portfolio_repository
from portfoliolab.routes.admin import register_admin_routes
from portfoliolab.routes.main import register_main_routes
from portfoliolab.security_logging import init_security_logging


def create_app(config_class=Config):
    app = Flask(__name__, template_folder="../templates", static_folder="../static")
    app.config.from_object(config_class)

    init_security_logging(app)

    login_manager.init_app(app)
    login_manager.login_view = "login"

    db_path = app.config["DATABASE_PATH"]
    portfolio_repository.init_db(db_path)

    @login_manager.user_loader
    def load_user(user_id):
        row = portfolio_repository.get_user_by_id(db_path, user_id)
        return User(row) if row else None

    register_template_filters(app)
    register_auth_routes(app, db_path)
    register_main_routes(app, db_path)
    register_admin_routes(app, db_path)

    return app
