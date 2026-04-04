from flask import jsonify, redirect, render_template, request, url_for
from flask_login import current_user, login_user

from portfoliolab.auth import repository
from portfoliolab.auth.user import User


def register_auth_routes(app, db_path):
    @app.route("/register", methods=["GET", "POST"])
    def register():
        if current_user.is_authenticated:
            return redirect(url_for("dashboard"))

        if request.method == "GET":
            return render_template("signup.html")

        username = (request.form.get("username") or "").strip()
        email = (request.form.get("email") or "").strip().lower()
        password = request.form.get("password")
        confirm = request.form.get("confirm_password")

        if not username or not email or not password:
            return jsonify(error="Please complete all required fields"), 400
        if password != confirm:
            return jsonify(error="Passwords do not match"), 400
        if len(password) < 8:
            return jsonify(error="Password must be at least 8 characters"), 400
        if repository.get_user_by_email(db_path, email):
            return jsonify(error="An account with that email already exists"), 409
        if repository.get_user_by_username(db_path, username):
            return jsonify(error="That username is already taken"), 409

        repository.create_user(db_path, username, email, password)
        return jsonify(message="Account created"), 201

    @app.route("/login", methods=["GET", "POST"])
    def login():
        if current_user.is_authenticated:
            return redirect(url_for("dashboard"))

        if request.method == "GET":
            return render_template("login.html")

        email = (request.form.get("email") or "").strip().lower()
        password = request.form.get("password")
        row = repository.get_user_by_email(db_path, email)

        if not row:
            return jsonify(error="No account found with that email"), 404
        if not row["is_active"]:
            return jsonify(error="Account disabled"), 403
        if not repository.check_password(row["password_hash"], password):
            return jsonify(error="Incorrect password"), 401

        login_user(User(row))
        return jsonify(message="Logged in", user=row["username"]), 200
