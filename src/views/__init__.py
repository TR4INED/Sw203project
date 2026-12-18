"""Views: the render layer.

It also installs the measurement filters every template uses for FR-21, so a template
prints `{{ measurement.weight_kg|unit_weight(current_user.units) }}` and never converts
or formats a unit itself. The filters are named `unit_*` because Jinja already has a
`length` filter, and a second one under the same name would shadow it.
"""
from services import units


def register_template_helpers(app):
    """Install the unit filters on the app's template environment (FR-21)."""
    app.add_template_filter(units.format_weight, "unit_weight")
    app.add_template_filter(units.format_height, "unit_height")
    app.add_template_filter(units.format_length, "unit_length")
    app.add_template_filter(units.format_distance, "unit_distance")
    app.add_template_filter(units.weight_number, "unit_weight_number")
    app.add_template_filter(units.height_number, "unit_height_number")
    app.add_template_filter(units.length_number, "unit_length_number")
