from flask import Flask, render_template, redirect, url_for, flash, request, jsonify
from flask_login import LoginManager, UserMixin, login_user, logout_user, login_required, current_user
from config import Config
import models

login_manager = LoginManager()

# Flask-Login needs a User class with specific properties.
class User(UserMixin):
    def __init__(self, row):
        self.id       = row['id']
        self.username = row['username']
        self.email    = row['email']
        self.role     = row['role']
        self.active   = bool(row['is_active'])

    def get_id(self):
        return str(self.id)

    @property
    def is_active(self):
        return self.active

def create_app(config_class=Config):
    app = Flask(__name__)
    app.config.from_object(config_class)

    login_manager.init_app(app)
    login_manager.login_view = 'login'

    db_path = app.config['DATABASE_PATH']

    # Create tables on startup if they don't exist
    models.init_db(db_path)

    @login_manager.user_loader
    def load_user(user_id):
        row = models.get_user_by_id(db_path, user_id)
        return User(row) if row else None

    @app.route('/')
    def home():
        if current_user.is_authenticated:
            return redirect(url_for('dashboard'))
        return render_template('home.html')

    @app.route('/register', methods=['GET', 'POST'])
    def register():
        if current_user.is_authenticated:
            return redirect(url_for('dashboard'))
        if request.method == 'GET':
            return render_template('signup.html')
        if request.method == 'POST':
            username = request.form.get('username')
            email    = request.form.get('email')
            password = request.form.get('password')
            confirm  = request.form.get('confirm_password')

            if password != confirm:
                return jsonify(error='Passwords do not match'), 400
            if models.get_user_by_email(db_path, email):
                return jsonify(error='An account with that email already exists'), 409
            if models.get_user_by_username(db_path, username):
                return jsonify(error='That username is already taken'), 409

            models.create_user(db_path, username, email, password)
            return jsonify(message='Account created'), 201

    @app.route('/login', methods=['GET', 'POST'])
    def login():
        if current_user.is_authenticated:
            return redirect(url_for('dashboard'))
        if request.method == 'GET':
            return render_template('login.html')
        if request.method == 'POST':
            email    = request.form.get('email')
            password = request.form.get('password')
            row      = models.get_user_by_email(db_path, email)

            if not row:
                return jsonify(error='No account found with that email'), 404
            if not models.check_password(row['password_hash'], password):
                return jsonify(error='Incorrect password'), 401
            if not row['is_active']:
                return jsonify(error='Your account has been disabled'), 403

            login_user(User(row))
            return jsonify(message='Logged in', user=row['username']), 200

    @app.route('/logout')
    @login_required
    def logout():
        logout_user()
        flash('You have been logged out.', 'success')
        return redirect(url_for('home'))

    @app.route('/dashboard')
    @login_required
    def dashboard():
        return render_template('dashboard.html')

    return app