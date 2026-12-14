"""SummaryView: the daily health and fitness summary page."""
from flask import render_template


class SummaryView:
    @staticmethod
    def summary_page(user, day, data):
        return render_template("summary.html", user=user, day=day, data=data)
