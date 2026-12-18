"""Helpers shared by all controllers: who is logged in, and a login guard."""
from functools import wraps

from flask import flash, g, redirect, request, session, url_for

from models.user import User


def current_user():
    """Return the logged-in User, or None."""
    if "user" not in g:
        user_id = session.get("user_id")
        g.user = User.get(user_id) if user_id else None
    return g.user


def login_required(view):
    """Redirect to the login page when nobody is logged in (FR-02)."""
    @wraps(view)
    def wrapped(*args, **kwargs):
        if current_user() is None:
            flash("Please log in to continue.", "error")
            return redirect(url_for("auth.login", next=request.path))
        return view(*args, **kwargs)
    return wrapped
