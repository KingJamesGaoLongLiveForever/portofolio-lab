from datetime import datetime


def register_template_filters(app):
    @app.template_filter("currency")
    def currency(value):
        amount = float(value or 0)
        prefix = "-" if amount < 0 else ""
        return f"{prefix}${abs(amount):,.2f}"

    @app.template_filter("signed_currency")
    def signed_currency(value):
        amount = float(value or 0)
        if amount > 0:
            return f"+${amount:,.2f}"
        if amount < 0:
            return f"-${abs(amount):,.2f}"
        return "$0.00"

    @app.template_filter("quantity")
    def quantity(value):
        amount = float(value or 0)
        if amount.is_integer():
            return f"{int(amount):,}"
        return f"{amount:,.2f}"

    @app.template_filter("short_date")
    def short_date(value):
        if not value:
            return ""
        try:
            return datetime.strptime(value, "%Y-%m-%d %H:%M:%S").strftime("%b %d, %Y")
        except ValueError:
            return value
