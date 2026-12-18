"""SharingController: publish routines, browse shared routines and save copies (FR-18 to FR-20)."""
from flask import Blueprint, flash, redirect, request, url_for

from controllers.common.auth_utils import current_user, login_required
from models.routine import Routine
from models.user import User
from views.sharing_view import SharingView


class SharingController:
    # ---------------------------------------------------------------- FR-19
    def index(self):
        """The shared collection, optionally searched by title and narrowed to one creator (FR-23)."""
        user = current_user()
        search = (request.args.get("q") or "").strip()
        creator_id = self._selected_creator(request.args.get("creator"))
        try:
            own = Routine.for_user(user.user_id)
            creators = self._creators(Routine.published_by_others(user.user_id))
            shared = Routine.published_by_others(user.user_id, search=search, creator_id=creator_id)
            items = [{"routine": routine, "exercises": routine.exercises(),
                      "creator": creators.get(routine.user_id, "Unknown user"),
                      "copied": routine.owner_copy_exists(user.user_id)} for routine in shared]
        except OSError:
            flash("The shared routines could not be retrieved. Please try again.", "error")
            own, items, creators = [], [], {}
        return SharingView.browse_page(own, items, search=search, creators=creators,
                                       selected_creator=creator_id,
                                       filtered=bool(search) or creator_id is not None)

    def detail(self, routine_id):
        user = current_user()
        try:
            routine = Routine.get(routine_id)
        except OSError:
            flash("That routine could not be retrieved. Please try again.", "error")
            return redirect(url_for("sharing.index"))
        is_owner = routine is not None and routine.user_id == user.user_id
        if routine is None or (not routine.is_published and not is_owner):
            flash("That routine is not available. It may have been unpublished or removed.", "error")
            return redirect(url_for("sharing.index"))
        return SharingView.detail_page(routine, routine.exercises(), is_owner,
                                       routine.owner_copy_exists(user.user_id),
                                       self._creator_name(routine.user_id))

    # ---------------------------------------------------------------- FR-18
    def publish(self, routine_id):
        return self._set_published(routine_id, True)

    def unpublish(self, routine_id):
        return self._set_published(routine_id, False)

    def _set_published(self, routine_id, published):
        user = current_user()
        try:
            routine = Routine.get_for_user(routine_id, user.user_id)
        except OSError:
            flash("The routine could not be retrieved. Please try again.", "error")
            return redirect(url_for("sharing.index"))
        if routine is None:
            flash("That routine was not found, or it is not yours to publish.", "error")
            return redirect(url_for("sharing.index"))
        if routine.is_published == published:
            flash("That routine is already published." if published else "That routine is not published.", "info")
            return redirect(url_for("sharing.index"))
        if published and not routine.is_publishable():
            flash("This routine cannot be published yet. It needs a title and at least one exercise.", "error")
            return redirect(url_for("sharing.index"))
        try:
            routine.set_published(published)
        except (OSError, ValueError):
            flash("The routine could not be updated. Its previous publication status was kept.", "error")
            return redirect(url_for("sharing.index"))
        flash(f"\"{routine.title}\" is now published in the shared routines." if published
              else f"\"{routine.title}\" is no longer published.", "success")
        return redirect(url_for("sharing.index"))

    # ---------------------------------------------------------------- FR-20
    def copy(self, routine_id):
        user = current_user()
        try:
            routine = Routine.get(routine_id)
        except OSError:
            flash("That routine could not be retrieved. Please try again.", "error")
            return redirect(url_for("sharing.index"))
        if routine is None or not routine.is_published:
            flash("That shared routine is no longer available, so a copy cannot be saved.", "error")
            return redirect(url_for("sharing.index"))
        if routine.user_id == user.user_id:
            flash("This is your own routine, so there is nothing to copy.", "info")
            return redirect(url_for("sharing.detail", routine_id=routine_id))
        if routine.owner_copy_exists(user.user_id):
            flash("You already saved a copy of this routine. Your copy is in your routines list.", "info")
            return redirect(url_for("sharing.detail", routine_id=routine_id))
        try:
            copied = routine.copy_for(user.user_id)
        except OSError:
            flash("The copy could not be saved. No copy was added to your routines.", "error")
            return redirect(url_for("sharing.detail", routine_id=routine_id))
        flash(f"A copy of \"{copied.title}\" was saved to your routines. Editing it will not change the original.",
              "success")
        return redirect(url_for("sharing.index"))

    # ------------------------------------------------------------ helpers
    @staticmethod
    def _creator_name(user_id):
        try:
            user = User.get(user_id)
        except OSError:
            return "Unknown user"
        return user.name if user else "Unknown user"

    # ---------------------------------------------------------------- FR-23
    def _creators(self, published_routines):
        """{user_id: name} for everyone who has published a routine, for the filter menu.

        It is built from the whole collection, not the filtered one, so the menu does not
        collapse to the creator already chosen.
        """
        creators = {}
        for routine in published_routines:
            if routine.user_id not in creators:
                creators[routine.user_id] = self._creator_name(routine.user_id)
        return dict(sorted(creators.items(), key=lambda item: item[1].lower()))

    @staticmethod
    def _selected_creator(requested):
        """The creator the user filtered by, or None (FR-23 invalid-creator scenario)."""
        text = (requested or "").strip()
        if not text:
            return None
        if not text.isdigit():
            flash("Choose a creator from the list to filter the shared routines.", "error")
            return None
        return int(text)
