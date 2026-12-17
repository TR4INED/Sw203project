# Smart Health and Fitness Tracker

CSAI 203 - Introduction to Software Engineering, Fall 2026
Zewail City of Science, Technology and Innovation

| Team member | ID |
|---|---|
| Youssef abdelaal | 202400563 |
| Eyad Eslam Ibrahim | 202401218 |
| Eyad Al-Saeed Ahmed | 202508209 |

Team number: #
Team contact: s-youssef.abdelaal@zewailcity.edu.eg

## What the application is

A local web application for tracking health and fitness data, built with Flask and plain HTML and CSS. A user registers and signs in, records workouts with a calorie estimate, records meals and their food items against a daily calorie target, sets and manages fitness goals, creates workout routines, publishes them to a shared collection, and saves copies of routines published by other users.

Data is stored in CSV files in the `data/` folder. There is no database server, no JavaScript library and no network access at runtime: the pages and the charts are rendered on the server.

All 20 functional requirements of the SRS are implemented. Results are estimates for general information and are not medical advice.

## Pages

The navigation bar on every page links to these nine pages.

| Page | Route | What it shows |
|---|---|---|
| Dashboard | `GET /dashboard` | A welcome message, a prompt to add a weight so calorie estimates can be shown, and a link to every page |
| Daily summary | `GET /summary` | Workouts, nutrition, calorie target and active goals for one day (`?date=YYYY-MM-DD`) |
| Workouts | `GET /workouts` | Workout history with the estimated calories of each workout |
| Routines | `GET /routines` | The user's workout routines, their exercise counts and publication state |
| Meals | `GET /meals` | Meals on a date, the daily total and the comparison with the calorie target (`?date=YYYY-MM-DD`) |
| Progress | `GET /progress` | Weekly or daily charts for workouts and nutrition over the last 4, 8 or 12 weeks, with the numbers in a table |
| Goals | `GET /goals` | Fitness goals with progress and status actions |
| Shared routines | `GET /shared` | The routines the user published, and every routine published by other users |
| Profile | `GET /profile` | The user's account details and body measurements |

## All routes

| Method | Route | Purpose |
|---|---|---|
| GET | `/` | Sends a signed-in user to the dashboard, everyone else to the login page |
| GET | `/dashboard` | Dashboard page |
| GET, POST | `/login` | Sign in |
| POST | `/logout` | Sign out |
| GET, POST | `/register` | Create an account |
| GET, POST | `/profile` | View and update the profile |
| GET | `/workouts` | Workout history (FR-05) |
| GET, POST | `/workouts/new` | Record a workout (FR-04) |
| GET, POST | `/workouts/<id>/edit` | Edit a workout (FR-06) |
| GET, POST | `/workouts/<id>/delete` | Delete a workout after a confirmation page (FR-06) |
| GET | `/meals` | Meals on a date, daily total and calorie target (FR-09, FR-10, FR-11) |
| GET, POST | `/meals/new` | Record a meal with its food items (FR-08) |
| POST | `/meals/target` | Save the daily calorie target (FR-11) |
| GET, POST | `/meals/<id>/edit` | Edit a meal (FR-09) |
| GET, POST | `/meals/<id>/delete` | Delete a meal after a confirmation page (FR-09) |
| POST | `/meals/<id>/items/<item_id>/delete` | Remove one food item from a meal (FR-09) |
| GET | `/goals` | Goal list with progress and status (FR-13) |
| GET, POST | `/goals/new` | Create a goal (FR-12) |
| GET, POST | `/goals/<id>/edit` | Edit a goal (FR-13) |
| POST | `/goals/<id>/status` | Mark a goal completed or discontinued, or reactivate it (FR-13) |
| GET | `/summary` | Daily health and fitness summary (FR-15) |
| GET | `/progress` | Progress charts (FR-14) |
| GET | `/routines` | The user's routines (FR-16, FR-17) |
| GET, POST | `/routines/new` | Create a routine with its exercises (FR-16) |
| GET | `/routines/<id>` | One routine with its exercises (FR-17) |
| GET, POST | `/routines/<id>/edit` | Edit a routine and its exercises (FR-17) |
| GET, POST | `/routines/<id>/delete` | Delete a routine after a confirmation page (FR-17) |
| GET | `/shared` | Published routines, with publish and unpublish actions on the user's own (FR-18, FR-19) |
| GET | `/shared/<id>` | One published routine with its exercises and a copy action (FR-19, FR-20) |
| POST | `/shared/<id>/publish` | Publish a routine (FR-18) |
| POST | `/shared/<id>/unpublish` | Unpublish a routine (FR-18) |
| POST | `/shared/<id>/copy` | Save a copy of a published routine to the user's routines (FR-20) |
| GET | `/static/<path>` | Stylesheets |

Every route except `/`, `/login`, `/register`, `/logout` and the static files requires a signed-in user.

## Functional requirements

| FR | Requirement | Where it lives |
|---|---|---|
| FR-01 | User registration | `GET, POST /register` |
| FR-02 | Login and logout | `GET, POST /login`, `POST /logout` |
| FR-03 | View and update the profile | `GET, POST /profile` |
| FR-04 | Record a workout | `GET, POST /workouts/new` |
| FR-05 | View workout history | `GET /workouts` |
| FR-06 | Edit or delete a workout | `GET, POST /workouts/<id>/edit`, `/delete` |
| FR-07 | Estimate calories burned | `TrackerController._estimate`, `Workout.calories` |
| FR-08 | Record meals and food items | `GET, POST /meals/new` |
| FR-09 | View and manage meal history | `GET /meals`, `GET, POST /meals/<id>/edit`, `/delete`, `POST /meals/<id>/items/<item_id>/delete` |
| FR-10 | Calculate daily calorie intake | `Meal.daily_total`, shown on `GET /meals` |
| FR-11 | Set and monitor a daily calorie target | `POST /meals/target`, shown on `GET /meals` |
| FR-12 | Create and customize fitness goals | `GET, POST /goals/new` |
| FR-13 | Update and manage goals | `GET /goals`, `GET, POST /goals/<id>/edit`, `POST /goals/<id>/status` |
| FR-14 | View progress charts | `GET /progress` |
| FR-15 | View the daily health and fitness summary | `GET /summary` |
| FR-16 | Create a workout routine | `GET, POST /routines/new` |
| FR-17 | Edit or delete a workout routine | `GET /routines`, `GET /routines/<id>`, `GET, POST /routines/<id>/edit`, `/delete` |
| FR-18 | Publish and unpublish routines | `POST /shared/<id>/publish`, `/unpublish` |
| FR-19 | Browse and view shared routines | `GET /shared`, `GET /shared/<id>` |
| FR-20 | Save a copy of a shared routine | `POST /shared/<id>/copy` |

FR-01 to FR-10 are documented in `docs/phase4_traceability_report.md`, and FR-11 to FR-20 in `docs/phase5_final_report.md`.

## How the code is organised

The application follows the MVC split of the Phase 3 design document.

| Layer | Location | Contents |
|---|---|---|
| Model | `src/models/` | `User`, `Workout`, `Meal`, `FoodItem`, `Goal`, `Routine`, `RoutineExercise`, and `CsvStore`, the only class that reads and writes the CSV files |
| View | `src/views/` | View classes that render the Jinja2 templates in `src/views/templates/`, plus the stylesheets in `src/views/static/` |
| Controller | `src/controllers/` | One controller per feature, plus the shared helpers `auth_utils.py` and `form_utils.py` |
| Services | `src/services/` | `HealthCalculator` (calorie estimate) and `ProgressData` (the series behind the charts) |
| Data | `data/` | CSV files with the application data and the seed data |
| Tests | `tests/` | pytest tests for every layer |
| Docs | `docs/` | SRS, design document, phase reports and the phase 2 workload split |

```
src/app.py                      Flask app factory, run with python src/app.py
src/config.py                   Configuration: secret key and data folder
src/controllers/__init__.py     Registers every controller that defines register(app)
src/controllers/*.py            One controller per feature
src/models/*.py                 Models, and CsvStore underneath them
src/services/*.py               Calorie estimate and progress series
src/views/*.py                  View classes
src/views/templates/            Jinja2 templates, one folder per feature
src/views/static/               style.css, goals.css, meals.css, progress.css
data/*.csv                      Application data and seed data
tests/                          pytest tests and shared fixtures
deployment/                     Install steps and requirements.txt
docs/                           SRS, design document and phase reports
```

Each controller registers its own routes and navigation entry, so a feature can be added without editing a shared file.

## Data files

| File | Content |
|---|---|
| `data/users.csv` | Registered users and their profile, with hashed passwords |
| `data/workouts.csv` | Logged workouts with the estimated calories |
| `data/meals.csv` | Logged meals |
| `data/food_items.csv` | The food items of each meal |
| `data/goals.csv` | Fitness goals and their status |
| `data/routines.csv` | Workout routines and their publication state |
| `data/routine_exercises.csv` | The exercises of each routine, in order |

Each file starts with a header row, and a missing file is created with its header row. Deleting a file resets that part of the data.

## Setup and run

Python 3.10 or newer.

```bash
git clone https://github.com/TR4INED/Sw203project.git
cd Sw203project

python -m venv venv
source venv/bin/activate          # Windows: venv\Scripts\activate

pip install -r deployment/requirements.txt
python src/app.py
```

Then open http://127.0.0.1:5000.

The dependencies are `Flask>=3.0,<4.0` and `pytest>=8.0`; see `deployment/requirements.txt` and `deployment/README.md`.

## Demo accounts

The seed data in `data/` provides two accounts, so the application can be tried without registering.

| Email | Password | What it shows |
|---|---|---|
| demo@example.com | Demo1234 | Goals, routines (one published), recent workouts and meals, a 2200 kcal daily target |
| sara@example.com | Demo1234 | A second user who published a routine, so the shared collection is not empty |

A new account can also be created on the Register page.

## Configuration

| Setting | Environment variable | Default |
|---|---|---|
| Secret key for sessions | `SECRET_KEY` | `dev-secret-change-me` |
| Folder with the CSV files | `DATA_DIR` | `data/` in the repository root |

## Tests

```bash
python -m pytest
```

129 tests, all passing.

| Test file | Tests | Covers |
|---|---|---|
| `tests/test_auth.py` | 12 | FR-01 to FR-03: registration, login, logout, profile |
| `tests/test_workouts.py` | 12 | FR-04 to FR-07: recording, history, editing, deleting |
| `tests/test_health_calculator.py` | 4 | FR-07: the calorie estimate |
| `tests/test_csv_store.py` | 5 | The CSV data layer |
| `tests/test_meals.py` | 15 | FR-08 to FR-10: meals, food items, daily total |
| `tests/test_calorie_target.py` | 8 | FR-11: the daily calorie target |
| `tests/test_goals.py` | 21 | FR-12, FR-13: goals and their progress |
| `tests/test_summary.py` | 9 | FR-15: the daily summary |
| `tests/test_routines.py` | 17 | FR-16, FR-17: routines and their exercises |
| `tests/test_progress.py` | 10 | FR-14: the chart series |
| `tests/test_sharing.py` | 16 | FR-18 to FR-20: publishing, browsing and copying |

Every test runs against a temporary data folder, so the tests never change the files in `data/`.

## Not part of this submission

The 20 functional requirements of the SRS are complete. These items appear in the SRS description but are not among FR-01 to FR-20, and are not implemented:

- Imperial and metric unit switching. The profile and the data store stay metric.
- Body-measurement history beyond the height, weight, birth date, sex and activity level the profile already stores, and water, sleep, mood and reminders.
- The BMI, BMR, TDEE, heart rate zone and one-rep max calculators.
- Sharing a routine by searching for it by name. The shared collection lists every published routine.
- Cross-site request forgery protection, and a production secret key. `SECRET_KEY` still defaults to a development value.

## Documents

- [Software Requirements Specification](docs/CSAI203_SRS_Team%23_202400563.pdf)
- [Phase 3 design document](docs/CSAI%20203%20-%20Phase%203.pdf)
- [Phase 4 traceability report](docs/phase4_traceability_report.md)
- [Phase 5 final report](docs/phase5_final_report.md)
- [Phase 2 workload split](docs/workload)
- [Workload by student](WORKLOAD.md)
