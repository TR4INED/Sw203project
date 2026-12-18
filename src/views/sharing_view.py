"""SharingView: the shared routine collection and its detail page."""
from flask import render_template


class SharingView:
    @staticmethod
    def browse_page(own_routines, shared_items, search="", creators=None, selected_creator=None,
                    filtered=False):
        """The collection. search, creators and selected_creator are the FR-23 filter state."""
        return render_template("shared/browse.html", own_routines=own_routines,
                               shared_items=shared_items, search=search, creators=creators or {},
                               selected_creator=selected_creator, filtered=filtered)

    @staticmethod
    def detail_page(routine, exercises, is_owner, already_copied, creator):
        return render_template("shared/detail.html", routine=routine, exercises=exercises,
                               is_owner=is_owner, already_copied=already_copied, creator=creator)
