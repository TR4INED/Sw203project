# Phase 4 Report: Core Functionality Implementation

**CSAI 203 - Introduction to Software Engineering, Fall 2026**
**Project:** Smart Health & Fitness Tracker
**Team members:** Youssef Abdelaal (202400563), Eyad Eslam Ibrahim (202401218), Eyad Al-Saeed Ahmed (202508209)

## 1. Summary

The working prototype implements **10 of the 20 functional requirements (50%)** of the SRS: FR-01 to FR-10, covering user accounts and profile, workout tracking with calorie estimates, and meal and calorie tracking. FR-11 to FR-20 (daily calorie target, goals, progress charts, daily summary, and workout routines) are scheduled for the final phase. The application follows the MVC design from the Phase 3 design document, stores its data in CSV files, and runs locally without internet access.

All implemented features are covered by automated tests: **48 tests, all passing** (`python -m pytest`).

## 2. How to run and try the prototype

See `deployment/README.md` for the full steps. In short: install the packages in `deployment/requirements.txt`, run `python src/app.py`, and open http://127.0.0.1:5000. The seed data includes a demo account (`demo@example.com`, password `Demo1234`).

## 3. MVC structure

| Layer | Location | Contents |
|---|---|---|
| Model | `src/models/` | `User`, `Workout`, `Meal`, `FoodItem`, and `CsvStore` (the only class that reads and writes the CSV files) |
| View | `src/views/` | View classes (`AuthView`, `TrackerView`, `MealView`) that render the Jinja2 pages in `src/views/templates/`, plus `src/views/static/style.css` |
| Controller | `src/controllers/` | `AuthController`, `TrackerController`, `MealController` (Flask routes), plus shared helpers `auth_utils.py` and `form_utils.py` |
| Services | `src/services/` | `HealthCalculator` (calorie estimate) |
| Data | `data/` | CSV files with sample data |
| Tests | `tests/` | pytest tests for the data layer, accounts, workouts, calculator, and meals |

How a request flows: the browser calls a route, the Controller validates the input and calls the Model classes (which read or write CSV files through `CsvStore`), and the Controller then asks a View to render the page. Controllers register themselves automatically (`src/controllers/__init__.py`), so a feature can be added without editing shared files.

## 4. Implemented requirements and traceability

| FR | Requirement | Controller (route) | Model | View and templates | Tests |
|---|---|---|---|---|---|
| FR-01 | User registration | `AuthController.register` (`/register`) | `User.create`, `User.email_exists` | `AuthView.register_page`, `auth/register.html` | `test_auth.py`: registration tests (success with hashed password, missing fields, duplicate email, bad email and weak password, password mismatch) |
| FR-02 | Login and logout | `AuthController.login`, `logout`, `dashboard` (`/login`, `/logout`, `/dashboard`), `login_required` | `User.find_by_email`, `User.verify_password` | `AuthView.login_page`, `dashboard_page`, `auth/login.html`, `dashboard.html` | `test_auth.py`: login, generic error, empty fields, logout, protected pages |
| FR-03 | View and update profile | `AuthController.view_profile`, `update_profile` (`/profile`) | `User.update_profile` | `AuthView.profile_page`, `auth/profile.html` | `test_auth.py`: profile view and update, invalid values keep old data |
| FR-04 | Record a workout | `TrackerController.add_workout` (`/workouts/new`) | `Workout.create` | `TrackerView.workout_form`, `workouts/form.html` | `test_workouts.py`: record, missing fields, negative duration and invalid dates, login required |
| FR-05 | View workout history | `TrackerController.history` (`/workouts`) | `Workout.for_user` | `TrackerView.history_page`, `workouts/history.html` | `test_workouts.py`: newest first, empty state, only own workouts |
| FR-06 | Edit or delete a workout | `TrackerController.edit_workout`, `delete_workout` (`/workouts/<id>/edit`, `/delete`) | `Workout.get_for_user`, `save`, `delete` | `TrackerView.confirm_delete_page`, `workouts/confirm_delete.html` | `test_workouts.py`: edit, invalid edit, delete with confirmation, other users' workouts |
| FR-07 | Estimate calories burned | `TrackerController._estimate` | `Workout.calories` | calories column in `workouts/history.html` | `test_health_calculator.py`, `test_workouts.py`: estimate, no weight, unsupported activity |
| FR-08 | Record meals and food items | `MealController.add_meal` (`/meals/new`) | `Meal.create`, `FoodItem.create` | `MealView.meal_form`, `meals/form.html` | `test_meals.py`: several items, empty rows, no valid items, invalid values, missing date and type |
| FR-09 | View and manage meal history | `MealController.view_meals`, `edit_meal`, `delete_meal`, `delete_item` (`/meals`) | `Meal.for_user_on`, `Meal.save`, `Meal.delete`, `FoodItem.delete` | `MealView.meal_list_page`, `confirm_delete_page`, `meals/list.html`, `meals/confirm_delete.html` | `test_meals.py`: edit, invalid edit, remove item, remove last item, delete meal, other users' meals |
| FR-10 | Calculate daily calorie intake | `MealController.daily_intake` | `Meal.daily_total`, `Meal.total_and_skipped` | total line in `meals/list.html` | `test_meals.py`: total for a date, empty day, invalid stored calories |

### Scenarios handled and not applicable

- Every error scenario of FR-01 to FR-10 that applies to a local application is implemented: missing or invalid fields, duplicate email, generic login error, ownership checks, empty states, deletion confirmation, and save failures that keep the previous data.
- The FR-02 scenario "authentication service is temporarily unavailable" does not apply, because the application has no external authentication service.
- Save and read failures (`OSError`) are handled in the controllers with an error message. They are not covered by automated tests.

## 5. Scheduled for the final phase

| FR | Requirement | Status |
|---|---|---|
| FR-11 | Set and monitor a daily calorie target | Scheduled |
| FR-12 | Create and customize fitness goals | Scheduled |
| FR-13 | Update and manage goals | Scheduled |
| FR-14 | View progress charts | Scheduled |
| FR-15 | View daily health and fitness summary | Scheduled |
| FR-16 | Create a workout routine | Scheduled |
| FR-17 | Edit or delete a workout routine | Scheduled |
| FR-18 | Publish and unpublish workout routines | Scheduled |
| FR-19 | Browse and view shared workout routines | Scheduled |
| FR-20 | Save a copy of a shared workout routine | Scheduled |

## 6. Team contributions

| Student | Branch | Requirements | Main files |
|---|---|---|---|
| Student 1: youssef abdelaal | `feature/accounts` | FR-01, FR-02, FR-03 | `config.py`, `app.py`, `auth_utils.py`, `form_utils.py`, `user.py`, `auth_controller.py`, `auth_view.py`, account templates, `test_auth.py` |
| Student 2: Eyad Al-Saeed Ahmed  | `feature/workouts` | FR-04, FR-05, FR-06, FR-07 | `csv_store.py`, `workout.py`, `health_calculator.py`, `tracker_controller.py`, `tracker_view.py`, workout templates, workout and calculator tests |
| Student 3: Eyad Eslam Ibrahim | `feature/meals` | FR-08, FR-09, FR-10 | `meal.py`, `food_item.py`, `meal_controller.py`, `meal_view.py`, meal templates, `base.html`, `style.css`, `conftest.py`, this report |

Pull requests: Student 1 youssef abdelaal, Student 2 Eyad Al-Saeed Ahmed, Student 3Eyad Eslam Ibrahim. All branches were merged into the main branch and none was deleted.

## 7. Differences from the Phase 3 design and limitations

- Method names are written in Python style (`login_page` instead of `loginPage`). The CSV column names follow the data dictionary.
- The dashboard page is served by `AuthController.dashboard` (needed by FR-02). It is not a separate class in the Phase 3 class diagram.
- The calorie estimate is calculated by `HealthCalculator`, which the controller calls (as in sequence diagram 2). The Phase 3 class diagram also lists `Workout.estimate()`, which is not needed.
- The profile stores height and weight in metric units. Unit conversion is scheduled for the final phase.
- The prototype has no protection against cross-site request forgery (CSRF) and uses a development secret key unless `SECRET_KEY` is set.
