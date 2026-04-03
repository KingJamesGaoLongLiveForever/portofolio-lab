from flask import Flask, render_template, redirect, url_for, flash, request, jsonify
from flask_login import LoginManager, UserMixin, login_user, logout_user, login_required, current_user
from config import Config
import models

login_manager = LoginManager()

# Pass a User class to Flask-Login session manager and define class properties here
# UserMixin: inherit from this for 'is_active' property
class User(UserMixin):
    def __init__(self, row):
        self.id       = row['id']
        self.username = row['username']
        self.email    = row['email']
        self.role     = row['role']
        self.active   = bool(row['is_active'])

    def get_id(self):
        return str(self.id)

    # Is the user's account enabled (i.e. does it exist, is it not banned?)
    @property
    def is_active(self):
        return self.active

# Factory pattern to create app — use 'config_class' to enable multiple ways of building object
def create_app(config_class=Config):
    app = Flask(__name__)
    app.config.from_object(config_class)

    # Loop in login_manager object
    login_manager.init_app(app)
    login_manager.login_view = 'login'

    db_path = app.config['DATABASE_PATH']

    # Create tables on startup if they don't exist
    models.init_db(db_path)

    @login_manager.user_loader    # HOOK - on each page visit, find specific uesr in the database
    def load_user(user_id):
        row = models.get_user_by_id(db_path, user_id)
        return User(row) if row else None


    # Display different home page depending on whether user is authenticated
    # TODO: ensure render/redirect destinations match actual HTML pages
    @app.route('/')
    def home():
        if current_user.is_authenticated:
            return redirect(url_for('dashboard'))
        return render_template('home.html')


    # Render either signup page or register user, checking form logic
    # TODO: ensure frontend sends appropriate GET or POST requests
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

    # Perform 3-step security check 
    # 1) does this account already exist?   2) is account active?   3) does password match?
    # TODO: ensure frontend sends appropriate GET or POST request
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
            if not row['is_active']:
                return jsonify(error='Account disabled'), 403
            if not models.check_password(row['password_hash'], password):
                return jsonify(error='Incorrect password'), 401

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
