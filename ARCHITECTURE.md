# Architecture

The application is still the MVC application of phase 5: the same templates, the same
routes, the same CSV files and the same validation messages. What changed is how the
source is organised inside that MVC shape, and where the file handling lives.

Three things were added for the bonus round:

1. **One package per domain, each with its own blueprint** (`src/controllers/<domain>/`).
2. **An application factory with three named configurations** (`src/app.py`, `src/config.py`).
3. **A repository layer** that owns every read and write of the CSV files (`src/repositories/`).

Plus one more pattern, chosen because the code genuinely needed it: **Strategy for goal
progress measurement** (`src/services/goal_progress.py`).

Parts 2 and 3 of the bonus add five requirements (FR-21 to FR-25), an integration suite, a
coverage gate and a CI workflow. Section 11 at the end covers what they added.

---

## 1. Layers, and the one rule that keeps them apart

```
templates, static  ──┐
src/views/           │  View      render only; no data access
                     ▼
src/controllers/<domain>/   Controller  HTTP, sessions, validation, flash messages
                     ▼
src/services/        Service   calculations that span more than one record
src/models/          Model     entities and their queries, no file handling
                     ▼
src/repositories/    Repository  all CSV access and row mapping
                     ▼
src/repositories/csv_store.py   CsvStore  the only class that opens a CSV file
```

The rule: **only `src/repositories/` may import `csv_store`, and only `csv_store` may open
a file.** Controllers contain no `open()`, no `csv`, no column names, and no knowledge
that the data is stored in files at all. A `grep -r "csv" src/controllers` returns nothing.

## 2. Directory map

```
src/
├── app.py                     create_app(config_name, overrides) - the application factory
├── config.py                  BaseConfig, DevelopmentConfig, TestingConfig, ProductionConfig
├── controllers/
│   ├── __init__.py            DOMAINS list + register_blueprints(app)
│   ├── common/                auth_utils (current_user, login_required), form_utils (parsing)
│   ├── auth/                  __init__.py (blueprint + routes + nav), controller.py
│   ├── workouts/              "   (blueprint name: tracker)
│   ├── meals/                 "   (blueprint name: meal)
│   ├── goals/                 "   (blueprint name: goal)
│   ├── progress/              "   (blueprint name: progress)
│   ├── routines/              "   (blueprint name: routine)
│   ├── sharing/               "   (blueprint name: sharing)
│   ├── summary/               "   (blueprint name: summary)
│   ├── measurements/          "   (blueprint name: measurement)  FR-22
│   ├── calculators/           "   (blueprint name: calculator)   FR-25
│   └── export/                "   (blueprint name: export)       FR-24
├── models/                    User, Workout, Meal, FoodItem, Goal, Routine, RoutineExercise,
│                              Measurement
├── repositories/
│   ├── csv_store.py           CsvStore + TableSpec (moved here from models/)
│   ├── base.py                CsvRepository base class, to_float / to_int
│   ├── <entity>_repository.py one per table, eight in total
│   └── registry.py            RepositoryRegistry, build_registry, configure, current
├── services/
│   ├── health_calculator.py   MET-based calorie estimate (FR-07)
│   ├── nutrition.py           what a day's intake is (FR-10), shared by four pages
│   ├── goal_progress.py       Strategy pattern: one strategy per goal type
│   ├── progress_data.py       the chart series (FR-14)
│   ├── units.py               metric or imperial: the only place a unit is converted (FR-21)
│   ├── measurement_trend.py   the body-measurement chart series (FR-22)
│   ├── calculators.py         Strategy pattern: one strategy per formula (FR-25)
│   ├── passwords.py           Adapter pattern: hash and verify over hashlib.scrypt
│   └── export.py              the user's records as CSV text (FR-24)
└── views/                     the view classes and the templates/static folders (unchanged)
```

## 3. One request, end to end

`POST /workouts/new` with a form:

1. `controllers/workouts/__init__.py` registered the rule at startup:
   `blueprint.add_url_rule("/workouts/new", "add_workout", login_required(controller.add_workout), methods=["GET","POST"])`.
2. `WorkoutController.add_workout` validates the form (`controllers/common/form_utils.py`),
   asks `services/health_calculator.py` for the calorie estimate, then calls
   `Workout.create(...)`.
3. `models/workout.py` has no storage code; `Workout.create` asks the repository for it.
4. `repositories/workout_repository.py` turns the values into a row, appends it, and maps
   the stored row back to a `Workout` object.
5. `repositories/csv_store.py` writes `workouts.csv` through a temporary file and
   `os.replace`, so a failed write cannot leave a half-written file.
6. The controller flashes a message and redirects; `views/tracker_view.py` renders the
   history page from the objects the model returned.

## 4. Blueprints: one package per domain

Each package is a module in the sense the bonus asks for: it owns its blueprint, its URL
rules, its navigation entry and its controller class, and nothing outside it has to change
when it changes.

| Domain package | Blueprint name | Routes | Requirements |
|---|---|---|---|
| `auth` | `auth` | `/`, `/register`, `/login`, `/logout`, `/dashboard`, `/profile` | FR-01 to FR-03 |
| `summary` | `summary` | `/summary` | FR-15 |
| `workouts` | `tracker` | `/workouts`, `/workouts/new`, `.../<id>/edit`, `.../<id>/delete` | FR-04 to FR-07 |
| `routines` | `routine` | `/routines`, `/routines/new`, `/routines/<id>`, `.../edit`, `.../delete` | FR-16, FR-17 |
| `meals` | `meal` | `/meals`, `/meals/new`, `/meals/target`, `/meals/<id>/edit`, `.../delete`, `.../items/<id>/delete` | FR-08 to FR-11 |
| `progress` | `progress` | `/progress` | FR-14 |
| `goals` | `goal` | `/goals`, `/goals/new`, `/goals/<id>/edit`, `/goals/<id>/status` | FR-12, FR-13 |
| `sharing` | `sharing` | `/shared`, `/shared/<id>`, `.../publish`, `.../unpublish`, `.../copy` | FR-18 to FR-20, FR-23 |
| `measurements` | `measurement` | `/measurements`, `/measurements/new`, `.../<id>/edit`, `.../<id>/delete` | FR-22 |
| `calculators` | `calculator` | `/calculators` | FR-25 |
| `export` | `export` | `/export`, `/export/download` | FR-24 |

The workouts package keeps the blueprint name `tracker` on purpose: the blueprint name is
the endpoint prefix, so every `url_for("tracker.history")` in the templates and every URL
stays exactly as it was. Adding a domain means adding a folder and one line in
`controllers.DOMAINS`.

## 5. Application factory and configurations

```python
from app import create_app

create_app()                    # development: data/ in the repository root
create_app("testing")           # a fresh temporary data folder for this app
create_app("production")        # refuses to start with the development secret
create_app({"TESTING": True, "DATA_DIR": "/tmp/x"})   # the phase 5 call style, still supported
```

| | Development | Testing | Production |
|---|---|---|---|
| `ENVIRONMENT` | development | testing | production |
| `DEBUG` | on | off | off |
| `TESTING` | off | on | off |
| `DATA_DIR` | `data/` in the repo | a new temporary folder per app | `DATA_DIR` or `data/` |
| `SECRET_KEY` | development default | fixed test key | required, checked at startup |

`APP_CONFIG` selects the configuration for `python src/app.py` and for gunicorn, and
`SECRET_KEY` / `DATA_DIR` in the environment override the class defaults. An unknown name
raises `ValueError` listing the valid ones.

There is no global state coupling:

* The app is built from a configuration class, not from module-level settings.
* Each app builds its own `RepositoryRegistry` and keeps it on
  `app.extensions["repositories"]`. Two apps in one process therefore have separate data
  folders and separate stores; the test suite relies on this for every test.
* `repositories.current()` resolves the registry through the current app, so a request
  always uses its own app's repositories.

## 6. Repository pattern

Every CSV file has exactly one repository. A repository owns the table description (file
name, columns, ID column), the queries for its records, and the mapping between a row and
an entity. It returns entity objects, never raw rows, so callers never see a column name.

| CSV file | Repository | Returns |
|---|---|---|
| `users.csv` | `UserRepository` | `User`; `find_by_email`, `email_exists`, `add`, `update` |
| `workouts.csv` | `WorkoutRepository` | `Workout`; `for_user` (newest first), `get_for_user`, `add`, `save`, `delete` |
| `meals.csv` | `MealRepository` | `Meal`; `for_user_on`, `for_user`, `get_for_user`, `add`, `save`, `delete` |
| `food_items.csv` | `FoodItemRepository` | `FoodItem`; `for_meal`, `get`, `add`, `delete_for_meal`, `delete` |
| `goals.csv` | `GoalRepository` | `Goal`; `for_user` (active first), `active_for_user`, `get_for_user`, `add`, `save`, `delete` |
| `routines.csv` | `RoutineRepository` | `Routine`; `for_user` (newest first), `published`, `get_for_user`, `add`, `save`, `delete` |
| `routine_exercises.csv` | `RoutineExerciseRepository` | `RoutineExercise`; `for_routine` (in order), `replace_for_routine`, `delete_for_routine` |
| `measurements.csv` | `MeasurementRepository` | `Measurement`; `for_user` (newest first), `for_user_on`, `latest_for_user`, `get_for_user`, `add`, `save`, `delete` |

Ordering rules that used to sit in the models now sit in the queries that produce the
collection (`for_user`, `for_user_on`, `published`), which is where a collection's order
belongs. The error contract is unchanged: a read or write failure raises `OSError`, and
the controllers catch it exactly as before, so every "temporarily unavailable" message and
every "your previous data was kept" path behaves the same.

## 7. The extra pattern: Strategy for goal progress

**Why this pattern and not another.** A goal measures progress in four genuinely different
ways, and the code branched on the goal type in one growing method:

```python
if self.goal_type == "calorie_intake": ...      # average of the days with meals
elif self.goal_type == "workout_count": ...     # count / weeks
elif self.goal_type == "workout_minutes": ...   # minutes / weeks
elif self.goal_type == "calories_burned": ...   # kcal / weeks
else: return None
```

Four live variants with different arithmetic and a fifth coming the moment a new
measurement is added is the case Strategy is for. Each variant is now a class with one
method:

| Strategy | Goal type | Measures |
|---|---|---|
| `WorkoutsPerWeek` | `workout_count` | workouts in the period / weeks |
| `MinutesPerWeek` | `workout_minutes` | minutes in the period / weeks |
| `CaloriesBurnedPerWeek` | `calories_burned` | estimated calories / weeks |
| `AverageDailyIntake` | `calorie_intake` | mean of the days that have meals |

`STRATEGIES` maps a goal type to its strategy, `strategy_for()` looks one up, and
`measure_progress(goal, today)` runs it. A new goal type is a new class and one entry in
the map; no existing branch is edited. The comparison rule (`at_least` or `at_most`) stays
in `Goal.TYPES` and is applied once, in `_summary`, so the two directions cannot drift.

This also fixed a layering problem: `Goal` used to read `meals.csv` and `workouts.csv`
directly through the store. Now the period object asks `Workout.for_user` and `Meal.for_user`,
and reads only the kind of record the chosen strategy needs, so a workout goal does not
touch the meal files and a calorie-intake goal does not touch the workouts.

**Why not an Adapter over the CSV store.** `CsvStore` is already the adapter (a table
interface over `csv`), and a second implementation would exist only to be swapped in by
tests, which the temporary data folder already handles. It would add a layer without
removing a variation point.

**Why not a Strategy for the calorie estimate.** `HealthCalculator` has one formula
(MET x kg x hours) behind one table. A strategy family with a single implementation is a
pattern with nothing to choose between; the honest thing is to leave it as the small
service it is.

## 8. What did not change

* Every URL, HTTP method and endpoint name, so every `url_for` and every template is untouched.
* Every template file, stylesheet and static asset.
* The CSV file names and their columns, so `data/` and any existing data folder still work.
* The MVC folders: `models/`, `views/`, `controllers/`, and `services/` as before.
* Every validation rule, message, status code (400/401/500) and redirect target.
* The error handling: `OSError` from a read or write still produces the same message and
  the same fallback page.

## 9. Two compromises, stated plainly

1. **The models keep their class-method queries** (`User.find_by_email`,
   `Workout.for_user`, `Meal.daily_total`, ...). They are thin: each one calls a repository
   and contains no file handling. They were kept because the 129 phase-5 tests call them
   directly and two of those tests replace `Workout.for_user` to simulate a read failure;
   keeping the query names meant the test suite needed one import change and nothing else.
   The alternative, calling repositories straight from controllers, would have renamed
   those queries and rewritten tests, which the brief rules out.
2. **`repositories.current()` has a fallback.** Inside a request it resolves the app's own
   registry from `current_app`. Outside a request (a script, or a test that calls a model
   directly) it uses the registry of the app created last, because there is no app context
   to ask. That is the only module-level state left in the data layer, and it exists for
   code that runs outside a request.

## 10. Running and checking it

```bash
python -m pytest                                  # 412 tests
python -m pytest --cov=src --cov-report=term-missing   # coverage, currently 96.6%, gate 80%
python -m pytest tests/integration                # the route suite only
python src/app.py                                 # development server on :5000
APP_CONFIG=production SECRET_KEY=... python src/app.py
gunicorn --chdir src --bind 0.0.0.0:5000 "app:create_app()"   # the container command
```

## 11. Parts 2 and 3: the five new requirements, the suite and the gate

### FR-21, units: one helper, one filter set

Every stored measurement is metric: `users.csv` keeps `heightCm` and `weightKg`,
`measurements.csv` keeps `weightKg`, `waistCm`, `chestCm` and `hipsCm`. `services/units.py`
is the only place that converts or formats a unit, and `views/__init__.py` installs it as
the template filters `unit_weight`, `unit_height`, `unit_length`, `unit_distance` and the
`unit_*_number` variants used by form fields. A template therefore writes
`{{ entry.weight_kg|unit_weight(current_user.units) }}` and knows nothing about pounds.
`AuthController._measurements` reads the profile form in the user's own system and stores
metric, and a field the form did not show keeps its stored value, so switching system
never wipes a height.

The filters are named `unit_*` on purpose: Jinja already has a `length` filter, and a
second one under that name shadows it.

### FR-22, body measurements: a new domain, a new file, a new chart series

The full checklist from part 1, end to end: `models/measurement.py`,
`repositories/measurement_repository.py` plus one field on `RepositoryRegistry`,
`data/measurements.csv`, `controllers/measurements/` with its blueprint and navigation
entry, `views/measurement_view.py` and three templates. The chart series is
`services/measurement_trend.py`, one function per chart, scaled between the lowest and the
highest value in the period so a real change is visible; the page says so in its caption.
One entry per date is the rule, checked in the controller for both create and edit.

### FR-23, search and filter: a query grows, nothing else changes

`RoutineRepository.published(exclude_user_id, search, creator_id)` gained two optional
filters that narrow the same collection, so they combine. `Routine.published_by_others`
passes them through, `SharingController.index` reads `?q=` and `?creator=`, and the
template shows the search form with the creators taken from the unfiltered collection.

### FR-24, export: the service that reads five repositories

`services/export.py` reads workouts, meals with their food items, goals, routines with
their exercises, and body measurements, and turns them into one long-format CSV: one row
per recorded value, with `record_type, record_id, date, field, value, unit` columns. The
controller asks for rows or for the text, and the view turns the text into a download
response. It is the one place outside `src/repositories/` that uses the `csv` module, and
it uses it on a string in memory: it never opens a data file.

### FR-25, calculators: the second use of Strategy

`services/calculators.py` holds `Bmi`, `Bmr`, `Tdee` and `OneRepMax`, each a class with one
`calculate(inputs)` method, listed in `FORMULAS`. A formula whose inputs are missing
returns None, and `results()` reports it as not available with a hint saying what it
needs, so one missing value never hides the answers that could be given. The controller
converts the form to metric once; `results()` puts the answers back into the user's system.

### The suite, the gate and the workflow

* `tests/integration/` drives every route through `app.test_client()`, one module per
  domain, with fixtures for a user with a complete profile, a second user with a published
  routine, and a user with a week of records.
* `tests/integration/test_route_inventory.py` lists the 39 routes and their methods, and
  fails when a route exists without an inventory entry or without a `test_route_...` test.
* `.coveragerc` sets `source = src` and `fail_under = 80`; `deployment/requirements.txt`
  adds `pytest-cov`.
* `.github/workflows/ci.yml` installs, runs the suite with the three reports, fails the
  build under 80 percent, and uploads `htmlcov/` and `coverage.xml`.
* `docs/coverage-report.md` holds the measured summary, and `evidence/` holds the log, the
  HTML report and the XML report from the run on this tree.

One behaviour was hardened while the integration suite was written: a storage failure in
the middle of a two-file write used to be able to leave a routine without its exercises
(`Routine.create` now removes the routine again), and a second failure while restoring a
previous meal or routine list no longer hides the message the user needs to see.

## 12. The second pattern: an Adapter over password hashing

Item 1D asks for at least two of Singleton, Adapter and Strategy. Strategy is used twice
(goal progress and the calculator formulas); the second *pattern* is an Adapter, added for
this reason:

```python
hashlib.scrypt(password.encode(), salt=salt.encode(), n=32768, r=8, p=1,
               maxmem=132 * 32768 * 8 * 1).hex()
```

That is a procedural API: bytes in, bytes out, and the caller has to know the parameters,
the salt, the encoding and that the result is hex. `services/passwords.py` puts a small
interface in front of it:

| Element | Role |
|---|---|
| `PasswordHasher` | The interface the application depends on: `hash(password)` and `verify(password, stored)` |
| `ScryptPasswordHasher` | The Adapter: the only class that knows `hashlib.scrypt`, its parameters and the stored format |
| `password_hasher` | The instance the model uses |

`models/user.py` no longer imports `hashlib` or werkzeug's hashing helpers: it calls
`password_hasher.hash(...)` when an account is created and
`password_hasher.verify(password, self.password_hash)` when someone signs in. Swapping the
algorithm, or moving to another library, is a second class behind the same interface; no
model, controller or template changes.

The stored string keeps the format `users.csv` already holds:

```
scrypt:32768:8:1$<salt>$<hex digest>
```

so the seeded demo accounts still sign in, and `tests/test_passwords.py` proves it against
`data/users.csv` itself. A stored value that does not have that shape - an older plain
value, a truncated row, an empty cell - is answered with `False` rather than an exception,
because one corrupt record must not break the login page.
