from flask import Response, flash, jsonify, redirect, render_template, request, url_for
from flask_login import current_user, login_required, logout_user

from portfoliolab.exceptions import SecurityNotFoundError
from portfoliolab.services import market_data_service
from portfoliolab.services import portfolio_analytics_service
from portfoliolab.services import portfolio_service
from portfoliolab.services import reports_service
from portfoliolab.services import trade_context_service
from portfoliolab.security_logging import emit_security_event, sanitize_free_text


def _normalized_side(value):
    side = (value or "ALL").upper()
    return side if side in {"ALL", "BUY", "SELL"} else "ALL"


def _risk_ack_confirmed(form) -> bool:
    v = (form.get("risk_ack") or "").strip().lower()
    return v in ("1", "on", "true", "yes")


def register_main_routes(app, db_path):
    @app.route("/")
    def home():
        if current_user.is_authenticated:
            return redirect(url_for("dashboard"))
        return render_template("home.html")

    @app.route("/logout")
    @login_required
    def logout():
        uid = int(current_user.id)
        logout_user()
        emit_security_event(
            event_type="auth.logout.success",
            severity="info",
            component="auth.logout",
            action="logout",
            result="success",
            description="Session ended",
            reason_code="ok",
            user_id=uid,
            http_status=302,
        )
        flash("You have been logged out.", "success")
        return redirect(url_for("home"))

    @app.route("/dashboard")
    @login_required
    def dashboard():
        summary = portfolio_service.get_dashboard_snapshot(db_path, current_user.id)
        analytics = portfolio_analytics_service.build_dashboard_analytics(
            db_path, current_user.id
        )
        return render_template(
            "dashboard.html",
            summary=summary,
            analytics=analytics,
        )

    @app.route("/holdings")
    @login_required
    def holdings():
        holdings_summary = portfolio_service.get_holdings_summary(db_path, current_user.id)
        return render_template("holdings.html", holdings_summary=holdings_summary)

    @app.route("/reports")
    @login_required
    def reports():
        model = reports_service.build_reports_view_model(
            db_path,
            current_user.id,
            getattr(current_user, "role", "user") or "user",
        )
        return render_template("reports.html", report=model)

    @app.route("/reports/export.csv")
    @login_required
    def reports_export_csv():
        body = reports_service.build_user_csv(db_path, current_user.id)
        emit_security_event(
            event_type="reports.export.success",
            severity="info",
            component="reports.export",
            action="export_csv",
            result="success",
            description="User exported holdings CSV",
            reason_code="ok",
            user_id=int(current_user.id),
            object_ref="reports:csv",
            http_status=200,
        )
        return Response(
            body,
            mimetype="text/csv; charset=utf-8",
            headers={
                "Content-Disposition": "attachment; filename=portfolio-report.csv",
            },
        )

    @app.route("/transactions")
    @login_required
    def transactions():
        search = (request.args.get("search") or "").strip()
        side = _normalized_side(request.args.get("side"))
        transaction_rows = portfolio_service.get_transactions(
            db_path=db_path,
            user_id=current_user.id,
            search=search,
            side=side,
        )
        return render_template(
            "transactions_history.html",
            transactions=transaction_rows,
            search=search,
            selected_side=side,
        )

    @app.route("/trade", methods=["GET", "POST"])
    @login_required
    def trade():
        if request.method == "GET":
            symbol = (request.args.get("symbol") or "AAPL").strip().upper()
            side = (request.args.get("side") or "BUY").strip().upper()
            chart_range = (request.args.get("range") or "1M").strip().upper()
            if side not in {"BUY", "SELL"}:
                side = "BUY"
            api_key = app.config.get("ALPHAVANTAGE_API_KEY", "")
            security_error = None
            try:
                snapshot = trade_context_service.build_security_snapshot(
                    db_path, symbol, chart_range
                )
            except SecurityNotFoundError as exc:
                security_error = str(exc)
                snapshot = trade_context_service.minimal_snapshot_for_error(symbol, chart_range)
            news_items = market_data_service.get_security_news(symbol=symbol, api_key=api_key)
            return render_template(
                "trade.html",
                snapshot=snapshot,
                selected_side=side,
                news_items=news_items,
                security_error=security_error,
            )

        if not _risk_ack_confirmed(request.form):
            emit_security_event(
                event_type="trade.submit.validation_fail",
                severity="warning",
                component="trade.execute",
                action="trade",
                result="fail",
                description="Trade rejected missing risk acknowledgement",
                reason_code="risk_ack_required",
                user_id=int(current_user.id),
                http_status=400,
            )
            return (
                jsonify(
                    error="Confirm that you have reviewed the risk metrics before trading.",
                ),
                400,
            )

        symbol = request.form.get("symbol")
        asset_type = request.form.get("asset_type")
        side = request.form.get("side")

        try:
            quantity = float(request.form.get("quantity") or 0)
            api_key = app.config.get("ALPHAVANTAGE_API_KEY", "") or ""
            portfolio_service.create_trade(
                db_path=db_path,
                user_id=current_user.id,
                symbol=symbol,
                asset_type=asset_type,
                side=side,
                quantity=quantity,
                quote_api_key=api_key,
            )
        except ValueError as exc:
            emit_security_event(
                event_type="trade.submit.fail",
                severity="warning",
                component="trade.execute",
                action="trade",
                result="fail",
                description="Trade validation or business rule failure",
                reason=sanitize_free_text(str(exc), 200),
                reason_code="business_rule",
                user_id=int(current_user.id),
                object_ref=f"symbol:{(symbol or '').strip().upper() or 'UNKNOWN'}",
                http_status=400,
            )
            return jsonify(error=str(exc)), 400

        sym = (symbol or "").strip().upper() or "UNKNOWN"
        emit_security_event(
            event_type="trade.submit.success",
            severity="info",
            component="trade.execute",
            action="trade",
            result="success",
            description="Simulated trade recorded",
            reason_code="created",
            user_id=int(current_user.id),
            object_ref=f"symbol:{sym}",
            http_status=201,
        )
        return jsonify(message="Trade submitted successfully"), 201

    @app.route("/api/quote")
    @login_required
    def quote():
        symbol = request.args.get("symbol")
        chart_range = (request.args.get("range") or "1M").strip().upper()
        api_key = app.config.get("ALPHAVANTAGE_API_KEY", "")
        try:
            snapshot = trade_context_service.build_security_snapshot(
                db_path,
                (symbol or "").strip().upper(),
                chart_range,
            )
            news_items = market_data_service.get_security_news(symbol=symbol, api_key=api_key)
        except SecurityNotFoundError as exc:
            emit_security_event(
                event_type="market.quote.not_found",
                severity="info",
                component="api.quote",
                action="quote",
                result="fail",
                description="Requested symbol not found",
                reason=sanitize_free_text(str(exc), 200),
                reason_code="symbol_not_found",
                user_id=int(current_user.id),
                object_ref=f"symbol:{(symbol or '').strip().upper() or 'UNKNOWN'}",
                http_status=400,
            )
            return jsonify(error=str(exc)), 400

        return jsonify({**snapshot, "news": news_items})
