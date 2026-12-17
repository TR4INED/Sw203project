"""ProgressView: the progress chart page."""
from flask import render_template


class ProgressView:
    @staticmethod
    def progress_page(period, count, charts, buckets, goals, activities, available, has_data, ranges, target):
        return render_template("progress/index.html", period=period, count=count, charts=charts,
                               buckets=buckets, goals=goals, activities=activities, available=available,
                               has_data=has_data, ranges=ranges, target=target)
