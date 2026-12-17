"""SharingView: the shared routine collection and its detail page."""
from flask import render_template


class SharingView:
    @staticmethod
    def browse_page(own_routines, shared_items):
        return render_template("shared/browse.html", own_routines=own_routines, shared_items=shared_items)

    @staticmethod
    def detail_page(routine, exercises, is_owner, already_copied, creator):
        return render_template("shared/detail.html", routine=routine, exercises=exercises,
                               is_owner=is_owner, already_copied=already_copied, creator=creator)
