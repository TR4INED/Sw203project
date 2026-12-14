# Phase 5 Report: Final Functionality Implementation

**CSAI 203 - Introduction to Software Engineering, Fall 2026**
**Project:** Smart Health & Fitness Tracker
**Team members:** Youssef Abdelaal (202400563), Eyad Eslam Ibrahim (202401218), Eyad Al-Saeed Ahmed (202508209)

## 1. Summary

The application now implements **all 20 functional requirements (100%)** of the SRS: FR-01 to FR-10 were delivered in Phase 4, and FR-11 to FR-20 (daily calorie target, goals, progress charts, daily summary, and workout routines with publishing and copying) are delivered here. The MVC design, the CSV data store and the validation and error style of Phase 4 are unchanged; the new features follow the same pattern, and each new controller registers itself, so no shared file had to be rewritten to add a feature.

**129 automated tests, all passing** (`python -m pytest`): the 48 Phase 4 tests plus 81 new ones.

## 2. How to run and try it

See `deployment/README.md`. In short: install `deployment/requirements.txt`, run `python src/app.py`, and open http://127.0.0.1:5000.

| Account | Password | What it shows |
|---|---|---|
| demo@example.com | Demo1234 | Goals, routines (one published), recent workouts and meals, a 2200 kcal daily target |
| sara@example.com | Demo1234 | A second user who published a routine, so the shared collection is not empty |

## 3. Implemented requirements and traceability

| FR | Requirement | Controller (route) | Model / service | View and templates | Tests |
|---|---|---|---|---|---|
| FR-11 | Set and monitor a daily calorie target | `MealController.set_target` (`POST /meals/target`), `_target_status` | `User.update_profile` (the target is stored on the account) | `MealView.meal_list_page`, `meals/list.html` target strip | `test_calorie_target.py` |
| FR-12 | Create and customize fitness goals | `GoalController.create` (`/goals/new`), `_validate` | `Goal.create`, `Goal.TYPES` (supported measurements and their ranges) | `GoalView.goal_form`, `goals/form.html` | `test_goals.py` |
| FR-13 | Update and manage goals | `GoalController.index`, `edit`, `change_status` (`/goals`, `/goals/<id>/edit`, `POST /goals/<id>/status`) | `Goal.for_user`, `get_for_user`, `save`, `set_status`, `progress` | `GoalView.list_page`, `goals/list.html` | `test_goals.py` |
| FR-14 | View progress charts | `ProgressController.index` (`/progress`) | `ProgressData.series`, `bars`, `activity_totals`, `Goal.progress` | `ProgressView`, `progress/index.html` | `test_progress.py` |
| FR-15 | View daily health and fitness summary | `SummaryController.summary` (`/summary`) | `Workout.for_user`, `Meal.daily_total`, `Goal.active_for_user`, `User.calorie_target` | `SummaryView`, `summary.html` | `test_summary.py` |
| FR-16 | Create a workout routine | `RoutineController.create` (`/routines/new`), `_parse` | `Routine.create`, `RoutineExercise.replace_for_routine` | `RoutineView.form_page`, `routines/form.html` | `test_routines.py` |
| FR-17 | Edit or delete a workout routine | `RoutineController.edit`, `delete`, `detail` | `Routine.get_for_user`, `save`, `delete`, `RoutineExercise.replace_for_routine` | `routines/detail.html`, `routines/confirm_delete.html` | `test_routines.py` |
| FR-18 | Publish and unpublish routines | `SharingController.publish`, `unpublish` (`POST /shared/<id>/publish`, `/unpublish`) | `Routine.is_publishable`, `set_published` | `shared/browse.html`, `shared/detail.html` | `test_sharing.py` |
| FR-19 | Browse and view shared routines | `SharingController.index`, `detail` (`/shared`, `/shared/<id>`) | `Routine.published_by_others`, `get` | `SharingView.browse_page`, `detail_page` | `test_sharing.py` |
| FR-20 | Save a copy of a shared routine | `SharingController.copy` (`POST /shared/<id>/copy`) | `Routine.copy_for`, `owner_copy_exists` | `shared/detail.html`, `shared/browse.html` | `test_sharing.py` |

### Error scenarios covered

Every alternative scenario in FR-11 to FR-20 that applies to a local application is handled and tested:

- Missing, zero, negative, non-numeric or out-of-range values are rejected with a message naming the field (calorie target, goal target value, exercise sets, repetitions and minutes).
- A goal type that is not supported lists the supported types; a target date that is not after the start date is refused.
- Goals that belong to another user, routines that belong to another user, and food items that belong to another meal are all refused.
- A closed goal cannot be edited or closed again until it is reactivated, and the permitted actions are named.
- A routine cannot be published without a title and at least one exercise; publishing or unpublishing a routine you do not own is denied; publishing twice, or unpublishing something that is not published, is reported without changing anything.
- A routine that is unpublished or deleted while a user is looking at it disappears from the shared collection, and copying it is refused at the moment of the copy.
- A copy is only allowed once per source routine per user, so the same routine cannot pile up duplicates.
- Empty states are shown for every list: no goals, no routines, no published routines, no workouts or meals on a date, and no data in the charted period.
- Save and read failures (`OSError`) are caught: the previous data is kept, and the summary and charts say which part is unavailable instead of showing an empty or wrong value.

## 4. New data files

No database was added. The new features use three more CSV files in `data/`, read and written only by `CsvStore`:

| File | Columns | Used by |
|---|---|---|
| `data/goals.csv` | `goalId, userId, goalType, targetValue, startDate, targetDate, status` | FR-12, FR-13, FR-14, FR-15 |
| `data/routines.csv` | `routineId, userId, title, description, isPublished, publishedOn, copiedFromRoutineId, createdDate` | FR-16 to FR-20 |
| `data/routine_exercises.csv` | `exerciseId, routineId, name, sets, reps, minutes, position` | FR-16 to FR-20 |

The daily calorie target uses the `calorieTarget` column that already existed in `data/users.csv`, so the account record stays the single place a user's target lives.

## 5. Design decisions

- **Supported goal types.** Four measurements the application already records: workouts per week, workout minutes per week, calories burned per week (all "at least" targets) and average daily calorie intake (an "at most" target). Each type carries its own valid range, so a target that cannot be reached in a week is rejected.
- **How goal progress is measured.** The period runs from the start date to the target date and stops at today, so a goal in progress is never credited with days that have not happened. Weekly goals divide the period's total by its length in weeks. The calorie-intake goal averages only the days that have recorded meals, because counting unrecorded days as zero would report a target as met when nothing was logged. A goal with no records is shown as "not met yet", never as met.
- **Goal status changes.** An active goal can be marked completed or discontinued; a completed or discontinued goal can only be reactivated. Anything else is refused with the permitted actions named. Discontinuing never touches workout or meal history.
- **Exercise details.** Each exercise needs a name and either repetitions or minutes (or both), which covers strength and timed exercises in one row shape. Sets are optional and range 1-50. The order of the rows is the order the exercises are stored in, so reordering is done by editing the rows.
- **Publication and copying.** Publication is a column on the routine, separate from ownership. A published routine stays published when its owner edits it. A copy is a new routine with its own exercise rows and a `copiedFromRoutineId` link back to the original, so editing or deleting either one never touches the other. One copy per source routine per user.
- **Charts without internet.** The charts are server-rendered bars in HTML and CSS, with the exact numbers repeated in a table underneath. The application still needs no JavaScript library and no network connection.
- **Stylesheets.** Each new feature has its own small CSS file (`goals.css`, `progress.css`, `meals.css`) loaded from a `head` block in `base.html`, so the three students' branches do not all edit the same stylesheet and the branches merge without conflicts.

## 6. Workload split

The ten new requirements were divided along the ownership the team already had, so each student keeps one area and one set of files:

| Student | Branch | New requirements | Main new files |
|---|---|---|---|
| Student 1: Youssef Abdelaal | `feature/accounts` | FR-12, FR-13, FR-15 | `models/goal.py`, `goal_controller.py`, `summary_controller.py`, `goal_view.py`, `summary_view.py`, `templates/goals/`, `templates/summary.html`, `static/goals.css`, `test_goals.py`, `test_summary.py` |
| Student 2: Eyad Al-Saeed Ahmed | `feature/workouts` | FR-14, FR-16, FR-17 | `models/routine.py`, `models/routine_exercise.py`, `routine_controller.py`, `progress_controller.py`, `routine_view.py`, `progress_view.py`, `services/progress_data.py`, `templates/routines/`, `templates/progress/`, `static/progress.css`, `test_routines.py`, `test_progress.py` |
| Student 3: Eyad Eslam Ibrahim | `feature/meals` | FR-11, FR-18, FR-19, FR-20 | `sharing_controller.py`, `sharing_view.py`, `templates/shared/`, `static/meals.css`, `test_calorie_target.py`, `test_sharing.py`, plus the changes to `meal_controller.py`, `meal_view.py` and `templates/meals/list.html` |

The two new data models (`Goal`, `Routine`, `RoutineExercise`) are read by more than one area: the progress charts read goals, and the sharing features read routines. They are shared foundation files and are identical in all three branches, which is why the branches merge cleanly.

## 7. Not implemented, and why

The 20 functional requirements of the SRS are complete. The following items appear in the README description or in the Phase 4 limitations but are **not** part of FR-01 to FR-20, and are still open:

- Imperial/metric unit switching. The profile and the data store stay metric, as in Phase 4.
- Cross-site request forgery protection, and the development secret key fallback (`SECRET_KEY` still defaults to a development value).
- Body measurements, water, sleep, mood, reminders, and the BMI / BMR / TDEE / heart-rate-zone / one-rep-max calculators named in the README description.
- Sharing a routine by searching it by name; the shared collection lists every published routine instead.

## 8. Test evidence

```
$ python -m pytest
129 passed
```

| Test file | Tests | Covers |
|---|---|---|
| `test_auth.py`, `test_workouts.py`, `test_meals.py`, `test_csv_store.py`, `test_health_calculator.py` | 48 | FR-01 to FR-10 (Phase 4) |
| `test_goals.py` | 21 | FR-12, FR-13, and the goal progress values |
| `test_summary.py` | 9 | FR-15 |
| `test_routines.py` | 17 | FR-16, FR-17 |
| `test_progress.py` | 10 | FR-14 |
| `test_calorie_target.py` | 8 | FR-11 |
| `test_sharing.py` | 16 | FR-18, FR-19, FR-20 |

Every test runs against a temporary data folder, so the tests never change the CSV files in `data/`.
