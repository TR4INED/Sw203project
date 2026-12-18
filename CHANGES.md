# What this zip is

Bonus part 1, the architecture rework, applied to the repository as `main` stands on 17 December 2026. Nothing is pushed and nothing is committed: this is a working tree to review, commit and open as a pull request.

## What it was built from

- `origin/main` at `abd7040b185f99bd95f8aa0366719ea548dc4dd7`, 17 December 2026, 16:44. That is the merge of pull request #9, which put saeed's routines and progress work back after the earlier revert, on top of eslam's sharing merge at 16:40.
- The structure from `Sw203_bonus1_architecture` (14 December): eight domain packages each with its own blueprint, the application factory with development, testing and production configurations, the repository layer and its registry, the Strategy for goal progress, `ARCHITECTURE.md`, and `docs/BONUS_PARTS_2_3_PLAN.md`.

Every feature that is on `main` today is in here as a proper domain package: accounts, workouts, meals with the daily calorie target, goals, progress, routines, sharing and summary. The controllers in the domain packages have the same bodies as the flat controllers on `main`; only the `register(app)` block moved, into each domain's `__init__.py`.

## What it changes against `main`

35 files added, 11 removed, 13 modified.

Added:

```
ARCHITECTURE.md                              docs/BONUS_PARTS_2_3_PLAN.md
src/repositories/__init__.py                 src/repositories/base.py
src/repositories/csv_store.py                src/repositories/registry.py
src/repositories/user_repository.py          src/repositories/workout_repository.py
src/repositories/meal_repository.py          src/repositories/food_item_repository.py
src/repositories/goal_repository.py          src/repositories/routine_repository.py
src/repositories/routine_exercise_repository.py
src/controllers/__init__.py is rewritten, and each domain adds two files:
src/controllers/<domain>/__init__.py         src/controllers/<domain>/controller.py
  for auth, workouts, meals, goals, progress, routines, sharing and summary
src/controllers/common/__init__.py           src/controllers/common/auth_utils.py
src/controllers/common/form_utils.py
src/services/goal_progress.py                src/services/nutrition.py
```

Removed: the ten flat controller modules (`auth_controller.py`, `tracker_controller.py`, `meal_controller.py`, `goal_controller.py`, `progress_controller.py`, `routine_controller.py`, `sharing_controller.py`, `summary_controller.py`, `auth_utils.py`, `form_utils.py`) and `src/models/csv_store.py`, which moved to `src/repositories/csv_store.py`.

Modified: `src/app.py`, `src/config.py`, `src/controllers/__init__.py`, the seven files in `src/models/`, `src/services/progress_data.py` (it now asks `services/nutrition.py` for the day's intake), `tests/test_csv_store.py`, and `deployment/README.md` (it now documents `APP_CONFIG`).

## How it was checked, on this tree

| Check | Result |
|---|---|
| `python -m pytest` | 129 passed |
| URL rules | 33, the same count as `main` |
| Blueprints | 8, registered from the `DOMAINS` tuple |
| Navigation | the same nine entries in the same order |
| `python -m pytest --cov=src` | 91 percent, 1952 statements, 169 missed |
| Pages compared with `main` | 48 pages and stylesheets rendered from this tree and from `main` with the same seed data are byte for byte identical |
| Flows exercised by hand | set a calorie target, create a routine, publish it, sign in as the second user, see it under shared routines, copy it, and find the copy in that user's routines |
| `python src/app.py` | boots and serves `/login` with 200 |

## Which files differ from the 14 December zip, and why

- `README.md` and `WORKLOAD.md` are the repository's current versions. The 14 December zip carries older ones. **Do not replace them with the zip's.**
- `data/*.csv` are the repository's current files. The 14 December zip had the same content with Windows line endings, which would rewrite every row of all seven files if committed. Note that `data/workouts.csv` on `main` itself uses Windows line endings, so leave it exactly as it is.
- `.coverage` was left out; the 14 December zip contained a stray coverage database from its own test run.
- `.idea/` is not included. It is IDE state that the repository carries but the zip does not need.

Apart from those, every file here is identical to the 14 December zip.

## Before you push

1. Stage the deletions as well as the additions, or the ten flat controllers and `src/models/csv_store.py` will stay behind and the app will fail to import.
2. Do not stage `data/`. Nothing in it changes.
3. `README.md` still describes the plain controller and model layout, because it was written before this rework. Its "How the code is organised" section needs the blueprint and repository text once this is merged.
4. Decide whether `ARCHITECTURE.md` and `docs/BONUS_PARTS_2_3_PLAN.md` are being committed as bonus documentation. They are written for that purpose.
5. `deployment/README.md` now documents `APP_CONFIG`, so mention the three configuration names in the pull request description.
