from functools import wraps

from flask import abort
from flask_login import current_user, login_required


def admin_required(view_fn):
    """Require login and role ``admin``; otherwise HTTP 403."""

    @wraps(view_fn)
    @login_required
    def wrapped(*args, **kwargs):
        if getattr(current_user, "role", None) != "admin":
            abort(403)
        return view_fn(*args, **kwargs)

    return wrapped
