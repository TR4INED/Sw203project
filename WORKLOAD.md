# Workload 1 - Youssef Abdelaal (FR-12, FR-13, FR-15)

Branch: `feature/accounts`
Archive: `Sw203project-youssef-accounts`

This archive is the project as your branch should look: everything already on `main` (FR-01 to FR-10),
the shared foundation for the final phase, and your three requirements.

This note is committed once, on the accounts branch, and lands on `main` for the whole team. Only
this archive and the complete archive carry it; the other two student archives do not, so it can
never conflict.

## Your requirements

| FR | Requirement | Where it lives |
|---|---|---|
| FR-12 | Create and customize fitness goals | `GET/POST /goals/new` |
| FR-13 | Update and manage goals | `GET /goals`, `GET/POST /goals/<id>/edit`, `POST /goals/<id>/status` |
| FR-15 | View daily health and fitness summary | `GET /summary` (optional `?date=YYYY-MM-DD`) |

## Files you added

```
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

Both controllers register themselves (`register(app)`), so the navigation entries appear without
editing a shared file.

## What every branch changes

All three branches change these files, and they commit them in commits 1 and 2 of `COMMITS.md`,
byte for byte identical:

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

So "nothing else in the project was changed" would be wrong: every branch changes those files.
The reason it still merges cleanly is that all three commit exactly the same bytes, so git has
nothing to decide. Do not edit any of those files on your branch after you commit them, or you
will create the only conflict the team could have.

## How to run

```bash
python -m venv venv && source venv/bin/activate
pip install -r deployment/requirements.txt
python src/app.py
```

Open http://127.0.0.1:5000 and log in as `demo@example.com` / `Demo1234`.
Try: Goals (three active goals with progress), create a goal, mark one completed, then Daily summary.

## How to test

```bash
python -m pytest        # 78 tests: the 48 from Phase 4 plus your 30
```

## To merge

Follow `COMMITS.md`: it lists the exact commits, messages and files, in order. Then push your
branch and open the pull request. The three branches can be merged in any order; all six orders
were tested and every one is clean.
