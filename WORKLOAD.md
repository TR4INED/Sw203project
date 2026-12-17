# Workload - Smart Health and Fitness Tracker

CSAI 203 - Introduction to Software Engineering, Fall 2026
Zewail City of Science, Technology and Innovation

| Team member | ID |
|---|---|
| Youssef abdelaal | 202400563 |
| Eyad Eslam Ibrahim | 202401218 |
| Eyad Al-Saeed Ahmed | 202508209 |

This is one note for the whole group. It records who owned which part of the project in every phase, with the requirements, files, tests and branches for each student. All of it is taken from the repository history, the phase reports and the branch names.

## How the work was split

Each student kept one area of the application across the phases, and one set of files. The requirements were divided the same way.

| Phase | Youssef Abdelaal | Eyad Eslam Ibrahim | Eyad Al-Saeed Ahmed |
|---|---|---|---|
| Phase 2, SRS | Users and use cases (2.1, 2.3 to 2.8, 3.2) | Requirements (1.1 to 1.5, 2.2, 3.1, 3.4) | Domain model and interfaces (3.3, 3.5, appendices) |
| Phase 3, design | Detailed class diagram, sequence diagrams 1 to 3, data design | Sequence diagrams 4 to 6, wireframes | Sections 1 to 3, the MVC sections, conclusion |
| Phase 4, code | FR-01, FR-02, FR-03 (accounts) | FR-08, FR-09, FR-10 (meals) | FR-04, FR-05, FR-06, FR-07 (workouts) |
| Phase 5, code | FR-12, FR-13, FR-15 (goals and summary) | FR-11, FR-18, FR-19, FR-20 (calorie target and sharing) | FR-14, FR-16, FR-17 (progress charts and routines) |

Branches, all merged into `main`:

| Student | Phase 4 branch | Phase 5 branch |
|---|---|---|
| Youssef Abdelaal | `youssef-abdelaal` | `youssef-abdelaal_P2` |
| Eyad Eslam Ibrahim | `Eyad-Eslam` | `Eyad-Eslam-E2` |
| Eyad Al-Saeed Ahmed | `Eyad_Al-Saeed` | `Eyad_Al-Saeed.V2` |

## 1. Youssef Abdelaal (202400563)

Accounts, then goals and the daily summary.

### Requirements

| Phase | FR | Requirement | Where it lives |
|---|---|---|---|
| 4 | FR-01 | User registration | `GET, POST /register` |
| 4 | FR-02 | Login and logout | `GET, POST /login`, `POST /logout` |
| 4 | FR-03 | View and update the profile | `GET, POST /profile` |
| 5 | FR-12 | Create and customize fitness goals | `GET, POST /goals/new` |
| 5 | FR-13 | Update and manage goals | `GET /goals`, `GET, POST /goals/<id>/edit`, `POST /goals/<id>/status` |
| 5 | FR-15 | View daily health and fitness summary | `GET /summary` (optional `?date=YYYY-MM-DD`) |

### Files

```
Phase 4
src/app.py                             Flask app factory
src/config.py                          Secret key and data folder settings
src/controllers/__init__.py            Controller auto-registration
src/controllers/auth_controller.py     AuthController: register, login, logout, dashboard, profile
src/controllers/auth_utils.py          current_user and login_required
src/controllers/form_utils.py          Shared field validation
src/models/__init__.py                 Package marker
src/models/user.py                     User model, hashed passwords, profile fields
src/views/__init__.py                  Package marker
src/views/auth_view.py                 AuthView
src/views/templates/auth/login.html
src/views/templates/auth/register.html
src/views/templates/auth/profile.html
src/views/templates/dashboard.html
tests/test_auth.py                     12 tests

Phase 5
src/controllers/goal_controller.py     GoalController: create, edit, complete, discontinue, reactivate
src/controllers/summary_controller.py  SummaryController: workouts, nutrition, target and goals for a day
src/views/goal_view.py                 GoalView
src/views/summary_view.py              SummaryView
src/views/templates/goals/form.html    Create and edit a goal
src/views/templates/goals/list.html    Goals with progress bars and status actions
src/views/templates/summary.html       The daily summary page
src/views/static/goals.css             Styles for the status tags and progress bars
tests/test_goals.py                    21 tests
tests/test_summary.py                  9 tests
```

42 tests: `test_auth.py` 12, `test_goals.py` 21, `test_summary.py` 9.

Both phase 5 controllers register themselves with `register(app)`, so their navigation entries appear without editing a shared file.

He also prepared the shared foundation the three phase 5 branches carry identically: the `{% block head %}` in `base.html` so a page can load its own stylesheet, the seed data, `.gitignore`, the shared `Goal`, `Routine` and `RoutineExercise` models, and `docs/phase5_final_report.md`. Those files are listed under "What all three branches changed" below, because no single student owns them.

The repository records his commits under two author names, `youssef abdelaal` and `TR4INED`. Both belong to the same GitHub account, which is the account that owns the repository.

## 2. Eyad Eslam Ibrahim (202401218)

Meals, then the calorie target and routine sharing.

### Requirements

| Phase | FR | Requirement | Where it lives |
|---|---|---|---|
| 4 | FR-08 | Record meals and food items | `GET, POST /meals/new` |
| 4 | FR-09 | View and manage meal history | `GET /meals`, `GET, POST /meals/<id>/edit`, `/delete`, `POST /meals/<id>/items/<item_id>/delete` |
| 4 | FR-10 | Calculate daily calorie intake | `Meal.daily_total`, shown on `GET /meals` |
| 5 | FR-11 | Set and monitor a daily calorie target | `POST /meals/target`, the target strip on `GET /meals` |
| 5 | FR-18 | Publish and unpublish routines | `POST /shared/<id>/publish`, `/unpublish` |
| 5 | FR-19 | Browse and view shared routines | `GET /shared`, `GET /shared/<id>` |
| 5 | FR-20 | Save a copy of a shared routine | `POST /shared/<id>/copy` |

### Files

```
Phase 4
src/models/food_item.py                        FoodItem model
src/models/meal.py                             Meal model, daily total
src/controllers/meal_controller.py             MealController: meals, food items, daily intake
src/views/meal_view.py                         MealView
src/views/templates/meals/form.html            Record and edit a meal with its items
src/views/templates/meals/list.html            Meals of a date with the daily total
src/views/templates/meals/confirm_delete.html  Delete confirmation
src/views/static/style.css                     The shared stylesheet
src/views/templates/base.html                  The shared page layout
tests/conftest.py                              Shared test fixtures used by the whole suite
tests/test_meals.py                            15 tests
deployment/README.md                           Setup and run guide
docs/phase4_traceability_report.md             Phase 4 report

Phase 5
src/controllers/sharing_controller.py          SharingController: publish, unpublish, browse, detail, copy
src/views/sharing_view.py                      SharingView
src/views/templates/shared/browse.html         The user's routines and every published routine
src/views/templates/shared/detail.html         One published routine with its exercises and a copy action
src/views/static/meals.css                     Styles for the calorie target strip
src/controllers/meal_controller.py             Added set_target and _target_status (FR-11)
src/views/meal_view.py                         Passes the target status to the meal page
src/views/templates/meals/list.html            The calorie target strip
tests/test_calorie_target.py                   8 tests
tests/test_sharing.py                          16 tests
```

39 tests: `test_meals.py` 15, `test_calorie_target.py` 8, `test_sharing.py` 16. He also wrote `tests/conftest.py`, the shared fixtures the whole suite uses.

Phase 5 is 5 commits and 10 files, 583 lines added and 5 removed, merged in pull request #8. The tests cover publishing and unpublishing, refusal to publish someone else's routine or one without exercises, the empty shared collection, viewing a published routine, copying, refusing a second copy, refusing to copy your own routine, login protection on both pages, and the calorie target being stored on the account, recalculated when meals change, rejected when invalid, and kept per user.

## 3. Eyad Al-Saeed Ahmed (202508209)

Workouts, then the progress charts and routines.

### Requirements

| Phase | FR | Requirement | Where it lives |
|---|---|---|---|
| 4 | FR-04 | Record a workout | `GET, POST /workouts/new` |
| 4 | FR-05 | View workout history | `GET /workouts` |
| 4 | FR-06 | Edit or delete a workout | `GET, POST /workouts/<id>/edit`, `/delete` |
| 4 | FR-07 | Estimate calories burned | `TrackerController._estimate`, `Workout.calories` |
| 5 | FR-14 | View progress charts | `GET /progress` |
| 5 | FR-16 | Create a workout routine | `GET, POST /routines/new` |
| 5 | FR-17 | Edit or delete a workout routine | `GET /routines`, `GET /routines/<id>`, `GET, POST /routines/<id>/edit`, `/delete` |

### Files

```
Phase 4
src/models/csv_store.py                        CsvStore, the only class that reads and writes the CSV files
src/models/workout.py                          Workout model, calorie estimate
src/services/__init__.py                       Package marker
src/services/health_calculator.py              HealthCalculator
src/controllers/tracker_controller.py          TrackerController: record, history, edit, delete
src/views/tracker_view.py                      TrackerView
src/views/templates/workouts/form.html
src/views/templates/workouts/history.html
src/views/templates/workouts/confirm_delete.html
tests/test_workouts.py                         12 tests
tests/test_health_calculator.py                4 tests
tests/test_csv_store.py                        5 tests
deployment/requirements.txt                    Flask and pytest versions

Phase 5
src/controllers/routine_controller.py          RoutineController: create, detail, edit, delete
src/controllers/progress_controller.py         ProgressController: weekly and daily charts
src/services/progress_data.py                  ProgressData: the series behind the charts
src/views/routine_view.py                      RoutineView
src/views/progress_view.py                     ProgressView
src/views/static/progress.css                  Styles for the chart bars
src/views/templates/routines/list.html
src/views/templates/routines/form.html
src/views/templates/routines/detail.html
src/views/templates/routines/confirm_delete.html
src/views/templates/progress/index.html        Server-rendered bars with a table of the numbers
tests/test_routines.py                         17 tests
tests/test_progress.py                         10 tests
```

48 tests: `test_workouts.py` 12, `test_health_calculator.py` 4, `test_csv_store.py` 5, `test_routines.py` 17, `test_progress.py` 10.

`CsvStore` is the data layer every other feature reads and writes through, so the phase 4 work here is what the rest of the application is built on. The charts need no JavaScript: the bars are HTML and CSS, and the exact numbers are repeated in a table underneath, which keeps the application usable with no internet connection.

## What all three branches changed

All three phase 5 branches change the files below, and they commit them byte for byte identical, so the three branches merge without conflicts:

```
.gitignore                              New: ignores __pycache__, venv and COMMITS.md
src/views/templates/base.html           Adds a {% block head %} so a page can load its own stylesheet
data/users.csv                          Adds the second demo account, sara@example.com
data/workouts.csv, data/meals.csv       More demo rows, so the charts and the summary have something to show
data/food_items.csv                     The food items for those meals
data/goals.csv                          New: seed goals for the demo account
data/routines.csv                       New: seed routines, one of them published by sara@example.com
data/routine_exercises.csv              New: the exercises of those routines
deployment/README.md                    Documents the new pages and the second demo account
src/models/goal.py                      Shared: the Goal model and Goal.progress()
src/models/routine.py                   Shared: the Routine model, including published state
src/models/routine_exercise.py          Shared: the exercises of a routine, in order
```

These are shared foundation files rather than one student's work. The goal model is read by the progress charts and the summary, and the routine models are read by both the routines pages and the sharing pages, which is why they were prepared once and copied identically into the three branches.

## Repository history

The phase 5 routines and progress work was merged first in pull request #5, then reverted on 17 December in pull requests #6 and #7, which removed 13 files and 897 lines from `main`, and restored the same day in pull request #9 from `Eyad_Al-Saeed.V2`, which puts back exactly those 13 files and 897 lines. Nothing that exists on any branch is missing from `main`, and the full test suite passes on `main` as it stands.

## How to run and test

```bash
python -m venv venv
source venv/bin/activate          # Windows: venv\Scripts\activate
pip install -r deployment/requirements.txt
python src/app.py
```

Open http://127.0.0.1:5000 and sign in as `demo@example.com` / `Demo1234`. `sara@example.com` / `Demo1234` is a second account, so the shared routine collection has something in it.

```bash
python -m pytest
```

129 tests, all passing. They run against a temporary data folder, so they never change the files in `data/`.

## Points for the group to confirm before submitting

- The earlier Workload 1 note named a student archive for Youssef (`Sw203project-youssef-accounts`). No archive name for the other two students is recorded in the repository. Add them here if the submission needs one per student.
- The revert on 17 December is in the history but its reason is not recorded in the repository. If the submission has to explain the history, agree on that explanation before submitting.
