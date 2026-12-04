"""AuthView: the pages for registration, login, profile and dashboard."""
from flask import render_template


class AuthView:
    @staticmethod
    def login_page(errors=None, email="", next_url=""):
        return render_template("auth/login.html", errors=errors or [], email=email, next_url=next_url)

    @staticmethod
    def register_page(errors=None, form=None):
        return render_template("auth/register.html", errors=errors or [], form=form or {})

    @staticmethod
    def profile_page(user, errors=None, form=None):
        return render_template("auth/profile.html", user=user, errors=errors or [], form=form)

    @staticmethod
    def dashboard_page(user):
        return render_template("dashboard.html", user=user)
