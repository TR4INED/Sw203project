"""GoalView: the pages for creating and managing fitness goals."""
from flask import render_template

from models.goal import Goal


class GoalView:
    @staticmethod
    def list_page(items):
        """items is a list of {goal, progress} dictionaries; progress is None when it is unavailable."""
        return render_template("goals/list.html", items=items)

    @staticmethod
    def goal_form(title="Create a goal", errors=None, form=None):
        return render_template("goals/form.html", title=title, errors=errors or [], form=form or {},
                               goal_types=Goal.TYPES)
