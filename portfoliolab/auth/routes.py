from flask import jsonify, redirect, render_template, request, url_for
from flask_login import current_user, login_user

from portfoliolab.auth import repository
from portfoliolab.auth.user import User
from portfoliolab.security_logging import emit_security_event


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
            emit_security_event(
                event_type="auth.register.validation_fail",
                severity="warning",
                component="auth.register",
                action="register",
                result="fail",
                description="Missing required registration fields",
                reason_code="input_validation",
                http_status=400,
            )
            return jsonify(error="Please complete all required fields"), 400
        if password != confirm:
            emit_security_event(
                event_type="auth.register.validation_fail",
                severity="warning",
                component="auth.register",
                action="register",
                result="fail",
                description="Password confirmation mismatch",
                reason_code="password_mismatch",
                http_status=400,
            )
            return jsonify(error="Passwords do not match"), 400
        if len(password) < 8:
            emit_security_event(
                event_type="auth.register.validation_fail",
                severity="warning",
                component="auth.register",
                action="register",
                result="fail",
                description="Password below minimum length",
                reason_code="password_policy",
                http_status=400,
            )
            return jsonify(error="Password must be at least 8 characters"), 400
        if repository.get_user_by_email(db_path, email):
            emit_security_event(
                event_type="auth.register.duplicate_email",
                severity="info",
                component="auth.register",
                action="register",
                result="fail",
                description="Registration rejected duplicate email",
                reason_code="duplicate_email",
                http_status=409,
            )
            return jsonify(error="An account with that email already exists"), 409
        if repository.get_user_by_username(db_path, username):
            emit_security_event(
                event_type="auth.register.duplicate_username",
                severity="info",
                component="auth.register",
                action="register",
                result="fail",
                description="Registration rejected duplicate username",
                reason_code="duplicate_username",
                http_status=409,
            )
            return jsonify(error="That username is already taken"), 409

        repository.create_user(db_path, username, email, password)
        emit_security_event(
            event_type="auth.register.success",
            severity="info",
            component="auth.register",
            action="register",
            result="success",
            description="Account created",
            reason_code="created",
            http_status=201,
        )
        return jsonify(message="Account created"), 201

    @app.route("/login", methods=["GET", "POST"])
    def login():
        if current_user.is_authenticated:
            return redirect(url_for("dashboard"))

        if request.method == "GET":
            return render_template("login.html")

        email = (request.form.get("email") or "").strip().lower()
        password = request.form.get("password")
        if not email or password is None or password == "":
            emit_security_event(
                event_type="auth.login.validation_fail",
                severity="warning",
                component="auth.login",
                action="login",
                result="fail",
                description="Missing email or password",
                reason_code="input_validation",
                http_status=400,
            )
            return jsonify(error="Email and password are required"), 400

        row = repository.get_user_by_email(db_path, email)

        if not row:
            emit_security_event(
                event_type="auth.login.fail",
                severity="warning",
                component="auth.login",
                action="login",
                result="fail",
                description="Login failed unknown account",
                reason_code="account_unknown",
                http_status=404,
            )
            return jsonify(error="No account found with that email"), 404
        if not row["is_active"]:
            emit_security_event(
                event_type="auth.login.fail",
                severity="warning",
                component="auth.login",
                action="login",
                result="fail",
                description="Login blocked disabled account",
                reason_code="account_disabled",
                user_id=int(row["id"]),
                http_status=403,
            )
            return jsonify(error="Account disabled"), 403
        if not repository.check_password(row["password_hash"], password):
            emit_security_event(
                event_type="auth.login.fail",
                severity="warning",
                component="auth.login",
                action="login",
                result="fail",
                description="Login failed incorrect credential",
                reason_code="invalid_credentials",
                user_id=int(row["id"]),
                http_status=401,
            )
            return jsonify(error="Incorrect password"), 401

        login_user(User(row))
        emit_security_event(
            event_type="auth.login.success",
            severity="info",
            component="auth.login",
            action="login",
            result="success",
            description="User authenticated",
            reason_code="ok",
            user_id=int(row["id"]),
            http_status=200,
        )
        return jsonify(message="Logged in", user=row["username"]), 200
