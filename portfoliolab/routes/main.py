from flask import flash, jsonify, redirect, render_template, request, url_for
from flask_login import current_user, login_required, logout_user

from portfoliolab.services import market_data_service
from portfoliolab.services import portfolio_service


def _normalized_side(value):
    side = (value or "ALL").upper()
    return side if side in {"ALL", "BUY", "SELL"} else "ALL"


def register_main_routes(app, db_path):
    @app.route("/")
    def home():
        if current_user.is_authenticated:
            return redirect(url_for("dashboard"))
        return render_template("home.html")

    @app.route("/logout")
    @login_required
    def logout():
        logout_user()
        flash("You have been logged out.", "success")
        return redirect(url_for("home"))

    @app.route("/dashboard")
    @login_required
    def dashboard():
        summary = portfolio_service.get_dashboard_snapshot(db_path, current_user.id)
        return render_template("dashboard.html", summary=summary)

    @app.route("/holdings")
    @login_required
    def holdings():
        holdings_summary = portfolio_service.get_holdings_summary(db_path, current_user.id)
        return render_template("holdings.html", holdings_summary=holdings_summary)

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
            snapshot = market_data_service.get_security_snapshot(
                symbol=symbol,
                api_key=api_key,
                span=chart_range,
            )
            news_items = market_data_service.get_security_news(symbol=symbol, api_key=api_key)
            return render_template(
                "trade.html",
                snapshot=snapshot,
                selected_side=side,
                news_items=news_items,
            )

        symbol = request.form.get("symbol")
        asset_type = request.form.get("asset_type")
        side = request.form.get("side")

        try:
            quantity = float(request.form.get("quantity") or 0)
            price = float(request.form.get("price") or 0)
            portfolio_service.create_trade(
                db_path=db_path,
                user_id=current_user.id,
                symbol=symbol,
                asset_type=asset_type,
                side=side,
                quantity=quantity,
                price=price,
            )
        except ValueError as exc:
            return jsonify(error=str(exc)), 400

        return jsonify(message="Trade submitted successfully"), 201

    @app.route("/api/quote")
    @login_required
    def quote():
        symbol = request.args.get("symbol")
        chart_range = (request.args.get("range") or "1M").strip().upper()
        api_key = app.config.get("ALPHAVANTAGE_API_KEY", "")
        try:
            snapshot = market_data_service.get_security_snapshot(
                symbol=symbol,
                api_key=api_key,
                span=chart_range,
            )
            news_items = market_data_service.get_security_news(symbol=symbol, api_key=api_key)
        except ValueError as exc:
            return jsonify(error=str(exc)), 400

        return jsonify({**snapshot, "news": news_items})
