# Deployment and setup

The Smart Health & Fitness Tracker is a local Flask web application. It needs Python 3.10 or newer and no database server: all data is stored in CSV files in the `data/` folder.

## Install

```bash
# from the repository root
python -m venv venv
source venv/bin/activate          # Windows: venv\Scripts\activate
pip install -r deployment/requirements.txt
```

## Run

```bash
python src/app.py
```

Open http://127.0.0.1:5000 in a browser.

The pages are: Dashboard, Daily summary, Workouts, Routines, Meals, Progress, Goals, Shared routines and Profile.

## Demo account (seed data)

The `data/` folder contains sample data so the application can be tried straight away.

| Email | Password | Notes |
|---|---|---|
| demo@example.com | Demo1234 | Goals, routines, recent workouts and meals, a daily calorie target |
| sara@example.com | Demo1234 | A second user, so the shared routine collection has something in it |

You can also create your own account on the Register page.

## Run the tests

```bash
python -m pytest
```

The tests use a temporary data folder, so they never change the files in `data/`.

## Configuration

| Setting | Environment variable | Default |
|---|---|---|
| Secret key for sessions | `SECRET_KEY` | `dev-secret-change-me` (change it outside development) |
| Folder with the CSV files | `DATA_DIR` | `data/` in the repository root |

## Data files

| File | Content |
|---|---|
| `data/users.csv` | Registered users and their profile (passwords are stored hashed) |
| `data/workouts.csv` | Logged workouts with the estimated calories |
| `data/meals.csv` | Logged meals |
| `data/food_items.csv` | Food items of each meal |
| `data/goals.csv` | Fitness goals and their status |
| `data/routines.csv` | Workout routines and their publication state |
| `data/routine_exercises.csv` | The exercises of each routine, in order |

Each file starts with a header row. If a file is missing, the application creates it with its header row. To start from a clean state, delete the CSV files you want to reset.
