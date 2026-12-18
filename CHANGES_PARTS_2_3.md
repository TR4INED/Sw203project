# What this zip is

Bonus parts 2 and 3, the code half, applied on top of the part 1 architecture. Nothing is
pushed and nothing is committed: this is a working tree to review, commit and open as a
pull request. The documents (SRS v2, use case diagrams and descriptions, the design
document update) are a separate piece of work.

## What it adds

Five requirements, each in its own domain package with its own repository, model, view and
templates, in the shape part 1 established:

| FR | Requirement | Added |
|---|---|---|
| FR-21 | Metric or imperial units everywhere | `services/units.py`, the `unit_*` template filters, the units field and the imperial form fields on the profile, units on every page that prints a measurement |
| FR-22 | Log body measurements and chart the trend | `models/measurement.py`, `repositories/measurement_repository.py`, `data/measurements.csv`, `controllers/measurements/`, `services/measurement_trend.py`, `views/measurement_view.py`, three templates |
| FR-23 | Search and filter the shared routines | two filters on `RoutineRepository.published`, `Routine.published_by_others`, the search form on `/shared` |
| FR-24 | Export the user's own records as one CSV | `controllers/export/`, `services/export.py`, `views/export_view.py`, `/export` and `/export/download` |
| FR-25 | BMI, BMR, TDEE and one-rep max | `controllers/calculators/`, `services/calculators.py` (one Strategy per formula), `views/calculator_view.py` |
| 1D | A second design pattern next to Strategy | `services/passwords.py`: an Adapter (`PasswordHasher` / `ScryptPasswordHasher`) over `hashlib.scrypt`, used by `models/user.py`; ARCHITECTURE.md section 12 |

Part 3:

* `tests/integration/` - 209 tests driving every route through `app.test_client()`, plus
  the route inventory, the repository round trips and the factory tests.
* `tests/test_units.py`, `test_measurements.py`, `test_sharing_search.py`, `test_export.py`,
  `test_calculators.py` - 74 tests for the five requirements, and `tests/test_passwords.py`
  - 4 tests for the password Adapter.
* `.coveragerc` with `fail_under = 80`, `pytest-cov` in `deployment/requirements.txt`.
* `.github/workflows/ci.yml` - install, run with coverage, fail under 80 percent, upload
  the reports.
* `docs/coverage-report.md` and `evidence/` - the measured coverage and the run's log,
  HTML report and XML report.

## Measured on this tree

| Check | Result |
|---|---|
| `python -m pytest` | **416 passed** (129 from part 1, unchanged, all still green) |
| `python -m pytest --cov=src` | **96.61 %**, gate 80 % reached |
| Routes | 39 application routes in 11 blueprints |
| `python src/app.py` | boots on :5000; `/`, `/login`, `/register`, `/dashboard`, `/measurements`, `/calculators`, `/export`, `/export/download`, `/shared`, `/progress` all answer with the seed data |

## What to stage

Everything except `.coverage`, `__pycache__/` and `.pytest_cache/`. `data/measurements.csv`
is the only data file that changes: it is new, and the other seven are untouched.

## Three decisions worth knowing before you push

1. **Storage stays metric.** `users.csv` and `measurements.csv` keep kilograms and
   centimetres; the unit system is a presentation choice the user makes on the profile.
   Converting on write would make the files depend on a setting.
2. **One measurement entry per date.** A second entry for a date is refused with a message
   pointing at the existing entry. It keeps the chart unambiguous, and it is the rule the
   use case description needs for its alternate flow.
3. **Two small fixes to part 1's code**, both found by the integration suite:
   `Routine.create` now removes the routine again if saving its exercises fails, and the
   restore path in the meals and routines edit flows no longer lets a second storage
   failure hide the message. No behaviour that a test covered before has changed.
