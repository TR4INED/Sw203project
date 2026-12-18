"""Controllers: one package per domain, each with its own blueprint.

A domain package exposes ``register(app)``, which builds its blueprint and adds its
navigation entries. Adding a domain means adding its package to DOMAINS and a folder
next to the others; no other controller changes.
"""
import importlib

# The order is only the order the blueprints are registered in; the navigation itself
# is ordered by the first number of each entry.
DOMAINS = (
    "auth",
    "workouts",
    "meals",
    "goals",
    "progress",
    "routines",
    "sharing",
    "summary",
    "measurements",   # FR-22
    "calculators",    # FR-25
    "export",         # FR-24
)


def register_blueprints(app):
    """Register every domain blueprint and sort the navigation entries."""
    for name in DOMAINS:
        module = importlib.import_module(f"{__name__}.{name}")
        module.register(app)
    app.config["NAV"].sort()
