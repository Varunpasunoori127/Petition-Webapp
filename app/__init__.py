from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager
from flask_wtf import CSRFProtect

db = SQLAlchemy()
login_manager = LoginManager()
csrf = CSRFProtect()

def create_app():
    app = Flask(__name__)
    app.config.from_object('config.Config')

    db.init_app(app)
    login_manager.init_app(app)
    csrf.init_app(app)

    from .routes import petition_bp, auth_bp
    app.register_blueprint(petition_bp)
    app.register_blueprint(auth_bp, url_prefix="/auth")

    login_manager.login_view = 'auth.user_login'

    from app.models import User  # 👈 make sure to import here

    @login_manager.user_loader
    def load_user(user_id):
        return User.query.get(int(user_id))

    return app
