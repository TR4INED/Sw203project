"""The repository registry: the one place that builds and hands out the repositories.

The registry belongs to an application, not to a module: create_app() builds one for
each app it creates and stores it on app.extensions, so two apps in the same process
(two test apps, for example) never share data.
"""
from flask import current_app, has_app_context

from .csv_store import CsvStore
from .food_item_repository import FoodItemRepository
from .goal_repository import GoalRepository
from .meal_repository import MealRepository
from .measurement_repository import MeasurementRepository
from .routine_exercise_repository import RoutineExerciseRepository
from .routine_repository import RoutineRepository
from .user_repository import UserRepository
from .workout_repository import WorkoutRepository


class RepositoryRegistry:
    """Every repository the application uses, all sharing one store."""

    def __init__(self, store):
        self.store = store
        self.users = UserRepository(store)
        self.workouts = WorkoutRepository(store)
        self.meals = MealRepository(store)
        self.food_items = FoodItemRepository(store)
        self.goals = GoalRepository(store)
        self.routines = RoutineRepository(store)
        self.routine_exercises = RoutineExerciseRepository(store)
        self.measurements = MeasurementRepository(store)


def build_registry(data_dir):
    """Create a store for a data folder, and the repositories that use it."""
    store = CsvStore()
    store.configure(data_dir)
    return RepositoryRegistry(store)


_last_registry = None


def configure(registry):
    """Remember the registry of the app that was created last (see current())."""
    global _last_registry
    _last_registry = registry


def current():
    """The repositories of the app handling this request.

    Outside a request (a script, or a test that calls a model directly) the registry of
    the app that was created last is used, which is the app the caller is working with.
    """
    if has_app_context():
        registry = current_app.extensions.get("repositories")
        if registry is not None:
            return registry
    if _last_registry is None:
        raise RuntimeError(
            "No repositories are configured. Create the application with create_app() first."
        )
    return _last_registry
