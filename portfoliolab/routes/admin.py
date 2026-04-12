from flask import flash, redirect, render_template, request, url_for
from flask_login import current_user

from portfoliolab.auth import repository as auth_repository
from portfoliolab.auth.decorators import admin_required
from portfoliolab.repositories import portfolio_repository
from portfoliolab.services import admin_service
from portfoliolab.security_logging import emit_security_event, sanitize_free_text


def _parse_target_user_id(db_path):
    raw = (request.form.get("user_id") or "").strip()
    try:
        uid = int(raw)
    except ValueError:
        return None
    if uid < 1 or not portfolio_repository.get_user_by_id(db_path, uid):
        return None
    return uid


def register_admin_routes(app, db_path):
    @app.route("/admin/users")
    @admin_required
    def admin_users():
        users = portfolio_repository.list_users_for_admin(db_path)
        return render_template("admin/users.html", users=users)

    @app.route("/admin/users/set-active", methods=["POST"])
    @admin_required
    def admin_user_set_active():
        uid = _parse_target_user_id(db_path)
        if uid is None:
            emit_security_event(
                event_type="admin.user.set_active.validation_fail",
                severity="warning",
                component="admin.users",
                action="set_active",
                result="fail",
                description="Invalid target user for status change",
                reason_code="invalid_user_id",
                user_id=int(current_user.id),
                http_status=302,
            )
            flash("Invalid user.", "error")
            return redirect(url_for("admin_users"))
        want_active = request.form.get("is_active") == "1"
        if uid == current_user.id and not want_active:
            emit_security_event(
                event_type="admin.user.set_active.blocked",
                severity="warning",
                component="admin.users",
                action="set_active",
                result="fail",
                description="Admin attempted to disable own account",
                reason_code="self_disable",
                user_id=int(current_user.id),
                object_ref=f"user:{uid}",
                http_status=302,
            )
            flash("You cannot disable your own account from this panel.", "error")
            return redirect(url_for("admin_users"))
        portfolio_repository.set_user_is_active(db_path, uid, want_active)
        emit_security_event(
            event_type="admin.user.set_active.success",
            severity="info",
            component="admin.users",
            action="set_active",
            result="success",
            description="User active flag updated",
            reason_code="active" if want_active else "inactive",
            user_id=int(current_user.id),
            object_ref=f"user:{uid}",
            http_status=302,
        )
        flash("Account status updated.", "success")
        return redirect(url_for("admin_users"))

    @app.route("/admin/users/reset-password", methods=["POST"])
    @admin_required
    def admin_user_reset_password():
        uid = _parse_target_user_id(db_path)
        if uid is None:
            emit_security_event(
                event_type="admin.user.reset_password.validation_fail",
                severity="warning",
                component="admin.users",
                action="reset_password",
                result="fail",
                description="Invalid target user for password reset",
                reason_code="invalid_user_id",
                user_id=int(current_user.id),
                http_status=302,
            )
            flash("Invalid user.", "error")
            return redirect(url_for("admin_users"))
        pw = request.form.get("new_password") or ""
        try:
            auth_repository.set_user_password(db_path, uid, pw)
        except ValueError as exc:
            emit_security_event(
                event_type="admin.user.reset_password.fail",
                severity="warning",
                component="admin.users",
                action="reset_password",
                result="fail",
                description="Password reset rejected",
                reason=sanitize_free_text(str(exc), 200),
                reason_code="validation",
                user_id=int(current_user.id),
                object_ref=f"user:{uid}",
                http_status=302,
            )
            flash(str(exc), "error")
            return redirect(url_for("admin_users"))
        emit_security_event(
            event_type="admin.user.reset_password.success",
            severity="info",
            component="admin.users",
            action="reset_password",
            result="success",
            description="Admin reset user password",
            reason_code="ok",
            user_id=int(current_user.id),
            object_ref=f"user:{uid}",
            http_status=302,
        )
        flash("Password updated.", "success")
        return redirect(url_for("admin_users"))

    @app.route("/admin/transactions")
    @admin_required
    def admin_transactions():
        rows = portfolio_repository.get_all_transactions_with_username(db_path)
        return render_template("admin/transactions.html", transactions=rows)

    @app.route("/admin/analysis")
    @admin_required
    def admin_analysis():
        snapshot = admin_service.build_system_analysis_snapshot(db_path)
        return render_template("admin/analysis.html", analysis=snapshot)
