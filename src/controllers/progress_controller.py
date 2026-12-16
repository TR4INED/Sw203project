"""ProgressController: the progress charts (FR-14)."""
from flask import Blueprint, flash, request

from controllers.auth_utils import current_user, login_required
from models.goal import Goal
from services.progress_data import ProgressData
from views.progress_view import ProgressView


class ProgressController:
    def index(self):
        user = current_user()
        period, count = self._read_range(request.args)

        try:
            buckets = ProgressData.series(user.user_id, period, count)
            goals = [{"goal": goal, "progress": goal.progress()}
                     for goal in Goal.active_for_user(user.user_id)]
            activities = ProgressData.activity_totals(user.user_id, buckets)
            available = True
        except OSError:
            flash("Your progress data could not be retrieved, so the charts cannot be drawn. Please try again.",
                  "error")
            buckets, goals, activities, available = [], [], [], False
        return ProgressView.progress_page(
            period=period, count=count, charts=self._charts(user, period, buckets), buckets=buckets,
            goals=goals, activities=activities, available=available,
            has_data=ProgressData.has_data(buckets), ranges=ProgressData.RANGES[period],
            target=user.calorie_target)

    def _read_range(self, args):
        """Read and check the period and range of the charts (FR-14 invalid-range scenario)."""
        period = (args.get("period") or "weekly").strip().lower()
        if period not in ProgressData.PERIODS:
            flash("Choose a valid period: weekly or daily.", "error")
            period = "weekly"
        options = ProgressData.RANGES[period]
        default = ProgressData.DEFAULT_RANGE[period]
        requested = (args.get("count") or "").strip()
        if not requested:
            return period, default
        try:
            count = int(requested)
        except ValueError:
            count = None
        if count not in options:
            flash("Choose a valid range: " + ", ".join(str(option) for option in options) + ".", "error")
            return period, default
        return period, count

    def _charts(self, user, period, buckets):
        """The four charted metrics, each scaled to its own largest bucket."""
        per = "week" if period == "weekly" else "day"
        specs = [
            ("workouts", "Workouts recorded", f"Workouts you recorded in each {per}."),
            ("minutes", "Workout duration (minutes)", f"Minutes of exercise in each {per}."),
            ("calories", "Estimated calories burned (kcal)", f"Estimated calories burned in each {per}."),
            ("intake", "Calories eaten (kcal)", f"Calories from your recorded meals in each {per}."),
        ]
        charts = []
        for key, title, caption in specs:
            bars = ProgressData.bars(buckets, key)
            if key == "intake" and user.calorie_target:
                caption += f" Your daily calorie target is {user.calorie_target} kcal."
            charts.append({"key": key, "title": title, "caption": caption, "bars": bars,
                           "empty": all(bar["value"] == 0 for bar in bars)})
        return charts


def register(app):
    controller = ProgressController()
    blueprint = Blueprint("progress", __name__)
    blueprint.add_url_rule("/progress", "index", login_required(controller.index))
    app.register_blueprint(blueprint)
    app.config["NAV"].append((35, "Progress", "progress.index"))
