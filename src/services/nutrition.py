"""Nutrition totals shared by the meal page, the summary, the charts and the goals (FR-10).

One place defines what a day's intake is, so every page reports the same number.
"""
from models.meal import Meal


def daily_total(user_id, day):
    """Total calories of all valid food items on a date: (total, skipped_item_count)."""
    total, skipped = 0, 0
    for meal in Meal.for_user_on(user_id, day):
        meal_total, meal_skipped = meal.total_and_skipped()
        total += meal_total
        skipped += meal_skipped
    return total, skipped


def intake_by_date(user_id):
    """Total calories per recorded day, using the same values as the daily total (FR-10)."""
    totals = {}
    for meal in Meal.for_user(user_id):
        totals[meal.date] = totals.get(meal.date, 0) + meal.total()
    return totals
