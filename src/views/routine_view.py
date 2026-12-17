"""RoutineView: the pages for creating and managing workout routines."""
from flask import render_template


class RoutineView:
    @staticmethod
    def list_page(items):
        """items is a list of {routine, exercises} dictionaries."""
        return render_template("routines/list.html", items=items)

    @staticmethod
    def form_page(title="Create a routine", errors=None, form=None, rows=None):
        rows = list(rows or [])
        while len(rows) < 3:  # always show at least three empty exercise rows
            rows.append({"name": "", "sets": "", "reps": "", "minutes": ""})
        return render_template("routines/form.html", title=title, errors=errors or [], form=form or {},
                               rows=rows)

    @staticmethod
    def detail_page(routine, exercises):
        return render_template("routines/detail.html", routine=routine, exercises=exercises)

    @staticmethod
    def confirm_delete_page(routine, exercises):
        return render_template("routines/confirm_delete.html", routine=routine, exercises=exercises)
