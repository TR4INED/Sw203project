<div align="center">

**Zewail City of Science, Technology and Innovation**
University of Science and Technology
School of Computational Sciences and Artificial Intelligence

**CSAI 203 — Fall 2026**

**Introduction to Software Engineering**
**Smart Health & Fitness Tracker**

**Bonus Report**

</div>

| | |
|---|---|
| **Team Number** | # *(fill in the Moodle team id before exporting to PDF)* |
| **Team Members** | Youssef Abdelaal 202400563 · Eyad Eslam Ibrahim 202401218 · Eyad Al-Saeed Ahmed 202508209 |
| **Representative** | Youssef Abdelaal — s-youssef.abdelaal@zewailcity.edu.eg |
| **Deliverable name** | `CSAI203_BonusReport_TeamID_RepresentativeID.pdf` |
| **Repository** | the team's GitHub repository, `main` at the bonus merge commit |
| **Date** | 17 December 2026 |

---

# 1. Summary

We claim all three bonus parts, worth **5.0 additional grades**: the Flask architecture and design patterns (1A–1D, 3.0), the requirements evolution (2, 1.0), and the test-client integration suite with the coverage gate (3, 1.0).

The work was done after the Phase 5 delivery, on separate bonus branches merged into `main` through descriptive pull requests, and the branch names are kept. Nothing in the baseline behaviour changed: every URL, every template, every validation message and every CSV column is as it was, and the 129 tests that existed before the bonus still pass unchanged. The suite now runs **416 tests, all passing**; coverage is **96.61 percent** of 2715 statements with 92 missed and no module below 89, measured under the `.coveragerc` gate of 80.

| Bonus item | Grade | Claimed | Evidence in this report |
|---|---|---|---|
| 1A — Project-wide modularisation with Flask Blueprints | 0.5 | Yes | §3.1, Figures 3 and 4 |
| 1B — Application factory `create_app(config_name)` | 1.0 | Yes | §3.2, Figure 2 |
| 1C — Repository pattern for data access | 1.0 | Yes | §3.3, Figure 4 |
| 1D — Two additional patterns (Strategy and Adapter; the registry singleton documented alongside) | 0.5 | Yes | §3.4, §3.5, §3.6; Figures 5, 6 and 7 |
| 2 — Requirements evolution and change management | 1.0 | Yes | §2, SRS v2 and Design v2 |
| 3 — Test-client integration suite and ≥80% coverage in CI | 1.0 | Yes | §5, §6 |
| **Total** | **5.0** | | |

---

# 2. Claimed bonus checklist

The table names each scored item, what we implemented for it, and where a reader can check it without taking our word for it.

| # | Scored item | Grade | What we implemented | Where to check |
|---|---|---|---|---|
| **1A** | Project-wide modularization with Flask Blueprints: refactor a single-file `app.py` or a monolithic route layout into modular, domain-based blueprints, separating areas into clean sub-packages. | **0.5** | Eleven domain packages under `src/controllers/`, each owning its blueprint, its URL rules, its navigation entry and its controller class: `auth`, `workouts`, `meals`, `goals`, `progress`, `routines`, `sharing`, `summary`, and the three added for the bonus, `measurements`, `export`, `calculators`. One list, `controllers.DOMAINS`, is the only place a domain is registered. | `src/controllers/__init__.py`; `src/controllers/<domain>/__init__.py`; Figure 3 |
| **1B** | Application Factory Pattern `create_app(config_name)` across the project, initialising extensions cleanly and supporting separate Development, Testing (isolated test DB) and Production configurations without global state coupling. | **1.0** | `create_app(config_name=None, overrides=None)` with `DevelopmentConfig`, `TestingConfig` and `ProductionConfig`; environment overrides for `SECRET_KEY` and `DATA_DIR`; production refuses to start with the development secret; every testing app gets its own temporary data folder; each app keeps its own registry on `app.extensions`, so two apps in one process share nothing. | `src/app.py`, `src/config.py`; Figure 2; `tests/test_factory.py` |
| **1C** | Repository Pattern for data access: isolate all database queries or file I/O behind a dedicated Repository Layer, keeping Flask route handlers (controllers) completely decoupled from storage logic. | **1.0** | Eight repositories, one per CSV file, all extending `CsvRepository` and delegating to a single `CsvStore`. Repositories own the table description, the queries and the row-to-entity mapping, and return entity objects, never rows. `RepositoryRegistry` builds and hands them out. No controller contains `open()`, `csv` or a column name. | `src/repositories/`; Figure 4; `tests/test_repositories.py`; the grep in §3.3 |
| **1D** | Apply at least two additional design patterns (Singleton, Adapter, or Strategy) where architecturally justified. | **0.5** | **Strategy** for goal progress (four variants behind one interface, replacing a growing `if/elif` in `Goal`) and again for the health calculators (four formulas behind one interface). **Adapter** for password hashing: `PasswordHasher` as the target interface, `ScryptPasswordHasher` wrapping `hashlib.scrypt`, so the model asks for a hash and never imports the library. A third pattern, the per-application registry instance, is documented in §3.6 but not counted as one of the two. | `src/services/goal_progress.py`, `src/services/calculators.py`, `src/services/passwords.py`, `src/repositories/registry.py`; Figures 5, 6 and 7; §3.4, §3.5, §3.6 |
| **2** | Requirements evolution: add 5 new functional requirements (total 25) in an SRS v2 with 2 additional use case diagrams and corresponding IEEE use case descriptions; update the design document with updated class diagrams and at least one new sequence diagram. | **1.0** | FR-21 to FR-25 (unit system, body measurements with a trend, shared-routine search, personal records export, health calculators), all implemented. SRS v2 with the 25-row traceability matrix, two use case diagrams and five IEEE use case descriptions. Design v2 with four class diagrams of the refactored structure, two Strategy diagrams, one class diagram of the new domains and a new sequence diagram for the export flow. | `CSAI203_SRS_v2_*.pdf`, `CSAI203_Design_v2_*.pdf`; Figures 1–9 of this report |
| **3** | Flask test client integration suite and coverage: end-to-end HTTP route tests through `app.test_client()`, pytest-cov in GitHub Actions, at least 80% coverage across controllers and repositories. | **1.0** | `tests/integration/` with one module per domain, shared fixtures, a route-inventory test that walks `app.url_map`, and the storage-failure case for each domain; `.coveragerc` with `fail_under = 80`; a GitHub Actions workflow that runs the suite with coverage, fails under the gate and uploads the HTML and XML reports. | `tests/integration/`, `.coveragerc`, `.github/workflows/`; §5, §6 |

## 2.1 What the five new requirements added, and where

| Requirement | Domain package | New storage | New pattern use |
|---|---|---|---|
| FR-21 Unit system | `auth` (profile) + `services/units.py` | none — the `units` column already existed | — |
| FR-22 Body measurements | `measurements` | `measurements.csv` + `MeasurementRepository` | repository and factory extended for a new entity |
| FR-23 Search shared routines | `sharing` | none | a new query on `RoutineRepository` |
| FR-24 Export personal records | `export` | `RecordExport` in `services/export.py` | a service spanning five repositories |
| FR-25 Health calculators | `calculators` + `services/calculators.py` | none | the second Strategy family: `Bmi`, `Bmr`, `Tdee`, `OneRepMax` behind one interface |

---

# 3. Architectural justification and trade-offs

This section is the part the course asks for explicitly: how each pattern was implemented in the codebase, what it buys, and what it costs. Each subsection ends with the alternatives we considered and did not take, because a pattern is only justified against the thing it replaced.

## 3.1 Blueprints (1A)

**How it is implemented.** Each domain is a package with two files. `__init__.py` builds the `Blueprint`, registers the URL rules with their endpoints, contributes its navigation entries, and registers itself on the application. `controller.py` holds the controller class with one method per route. `controllers/__init__.py` holds the `DOMAINS` tuple and one function that imports each package and calls `register(app)`.

**Design benefits.**

- **A feature is one folder.** Adding body measurements meant adding `src/controllers/measurements/` and one name to `DOMAINS`. No existing controller, template or stylesheet was edited, and the three students' branches merged without touching the same files.
- **The endpoint prefix is the blueprint name**, so `url_for("tracker.history")` kept working through the refactor. That is why the workouts package is still called `tracker` even though its folder is `workouts`: the folder name is free, the endpoint prefix is not.
- **Navigation became data.** Each package contributes `(order, label, endpoint)` and the registration sorts them, so a new domain appears in the menu without editing `base.html`.

**Trade-offs.**

- **One more level of indirection for a small application.** For a single-file Flask application of 39 routes across 11 blueprints, `src/controllers/<domain>/__init__.py` plus `controller.py` is more files than a flat layout. We accepted it because the team is three people working in parallel and the file boundaries are what kept the merges clean.
- **Import-time work.** Blueprint registration happens when `register_blueprints(app)` runs, which means an import error in any domain package surfaces at application creation. That is the behaviour we want (it fails loudly at start-up rather than on the first request), but it does mean the factory cannot be built if one package is broken.
- **Two names for one thing.** The folder is `workouts` and the blueprint is `tracker`. A reader has to know that the endpoint prefix is the blueprint name to understand why. We chose the confusion over breaking every template.

**Alternatives rejected.** A single `app.py` with all routes (the Phase 4 layout) merges badly with three authors and gives no boundary to test. One blueprint for the whole application with grouped routes would give the registration shape without the package boundary, and would not have allowed a domain to own its own templates and navigation.

## 3.2 Application factory (1B)

**How it is implemented.** `create_app(config_name=None, overrides=None)` reads a configuration class by name (or takes a dictionary of overrides, which is how the test suite builds an app), applies the environment overrides, builds the repository registry for that configuration's data folder, stores it on `app.extensions["repositories"]`, and registers the blueprints. `APP_CONFIG` selects the configuration for `python src/app.py` and for gunicorn.

**Design benefits.**

- **Testing became possible without side effects.** `create_app("testing")` gives every test its own temporary data folder, so no test can see or change another test's data, and the CSV files in `data/` are never touched by a test run. Before the factory, tests had to be careful about ordering.
- **Configuration is a value, not a global.** `SECRET_KEY` and `DATA_DIR` come from the environment on top of a class, so the same checkout runs as development, as a test app, or in the container without editing a file.
- **Production fails closed.** Starting with `APP_CONFIG=production` and the development secret raises at start-up rather than serving with a known key.

**Trade-offs.**

- **The registry had to move onto the application.** Once two apps can exist in one process, a module-level registry is wrong: the second app would overwrite the first. `repositories.current()` therefore resolves through `current_app` when there is an app context.
- **One fallback remains, and we state it.** Outside a request — a script, or a test that calls a model directly — `current()` falls back to the registry of the app created last, because there is no app context to ask. That is the only module-level state left in the data layer. It exists because the phase-5 tests call model class methods directly, and rewriting them was out of scope.
- **A little ceremony per app.** `create_app` is 35 lines, and a reader has to follow configuration → registry → blueprints to see how the app is assembled.

**Alternatives rejected.** Module-level `app = Flask(__name__)` with `app.config` mutated per environment (the Phase 4/5 layout) is shorter but makes two apps in one process impossible and makes the test data folder a global decision.

## 3.3 Repository pattern (1C)

**How it is implemented.** One repository per CSV file, all extending `CsvRepository`, which provides the shared helpers (`_rows`, `_find`, `_add`, `_update`, `_delete`, `_delete_where`) over a single `CsvStore`. Each subclass declares its `TableSpec` and adds the queries its domain needs. `RepositoryRegistry` holds one of each and the one store they share; `build_registry(data_dir)` creates the pair for an application.

**Design benefits.**

- **The controllers cannot see the storage.** `grep -r "csv" src/controllers` returns nothing; no controller opens a file or names a column. That is checkable in one command, which is what makes the rule a rule rather than an intention.
- **A new entity is a new repository and one line in the registry.** FR-22 needed `measurements.csv`; the work was `MeasurementRepository`, a `Measurement` model, and a field on `RepositoryRegistry`. Nothing above the repository layer learned about the file.
- **The error contract is unchanged.** A failed read or write raises `OSError`, and every controller catches it exactly as before, so all the "temporarily unavailable" and "your previous data was kept" messages still hold. This mattered: the bonus was not allowed to change baseline behaviour.
- **Ordering moved into the queries** (`for_user` newest first, `published` in a stable order), which is where a collection's order belongs, instead of being re-sorted by each caller.

**Trade-offs.**

- **The models keep their class-method queries.** `User.find_by_email`, `Workout.for_user` and the rest are thin wrappers over a repository. Strict repository-pattern purity would have the controllers call repositories directly. We kept the wrappers because the 129 phase-5 tests call them, and two of those tests replace `Workout.for_user` to simulate a read failure. Keeping the names meant one import change in the test suite instead of a rewrite. This is a real compromise, and it is the one a reader should challenge us on.
- **One file per table is more files than one data module.** Eight repositories and a base class, for eight files. The cost is navigation; the benefit is that a query has exactly one home.
- **Every read is a full-file read.** `CsvStore.read_all` parses the whole file for every query. That is fine at the scale of one user's records and would not be fine at ten thousand; the repository boundary is exactly what would let us change it.

**Alternatives rejected.** A `DataStore` god-object with one method per query would have been fewer files and no boundary. An ORM was out of scope: the course requires offline operation with no server, and SQLite would have changed the data model the Phase 3 document describes.

## 3.4 Strategy for goal progress (1D, first pattern)

**How it is implemented.** `GoalProgressStrategy` declares `measure(period)`; `WorkoutsPerWeek`, `MinutesPerWeek`, `CaloriesBurnedPerWeek` and `AverageDailyIntake` implement it; `ProgressPeriod` holds the dates and reads the records once; `STRATEGIES` maps a goal type to an instance and `measure_progress(goal, today)` runs the chosen one.

**Design benefits.**

- **The branch disappeared from the model.** `Goal.progress` used to be a four-branch method that grew every time a measurement was added. Now a new goal type is a new class and one entry in the map, and no existing branch is edited — which is the open/closed property the pattern is for.
- **It fixed a layering problem at the same time.** `Goal` used to read `meals.csv` and `workouts.csv` directly. Now the period object asks the repositories through the models, and reads only the kind of record the chosen strategy needs, so a workout goal never touches the meal files.
- **The comparison rule stays in one place.** `at_least` versus `at_most` lives in `Goal.TYPES` and is applied once, so the two directions cannot drift apart.

**Trade-offs.**

- **More classes for four formulas.** Four small classes and a map, instead of twenty lines of `if/elif`. The cost is that a reader has to open `goal_progress.py` to see all four variants at once.
- **The map is a second place to edit.** Adding a goal type means editing `Goal.TYPES` *and* `STRATEGIES`. We accepted two edits over one growing method, because the two edits are in different layers and each is one line.
- **Indirection in the debugger.** A stack trace through a strategy names the class, not the goal type. We mitigated it by naming the classes after the measurement they compute.

**Alternatives rejected.** An Adapter over the CSV store: `CsvStore` is already the adapter (a table interface over `csv`), and a second implementation would exist only to be swapped in by tests, which the temporary data folder already handles. A Strategy for the calorie estimate: `HealthCalculator` has one formula behind one table, and a family with a single implementation is a pattern with nothing to choose between.

## 3.5 Adapter for password hashing (1D, second additional pattern)

**How it is implemented.** `services/passwords.py` declares `PasswordHasher` with `hash(password)` and `verify(password, hashed)`; `ScryptPasswordHasher` adapts `hashlib.scrypt` and `hashlib.compare_digest` to those two methods; `User` holds a hasher and calls the interface, never `hashlib`.

**Design benefits.**

- **The domain stops depending on a library's signature.** `hashlib.scrypt` wants a password, a salt and three cost parameters and returns bytes, with no verification step. None of that belongs in `User`. The interface reduces it to the two verbs the domain has: make a hash, check a hash.
- **The algorithm is replaceable in one class.** A move to argon2 is a new adapter and one line where the hasher is chosen; no model, controller or test that hashes a password changes.
- **Tests can run a cheap adapter.** A test that only needs a password to exist does not have to pay scrypt's cost, because it can inject a different `PasswordHasher` rather than monkey-patching the model.

**Trade-offs.**

- **One more file and one more hop** for what is two lines of library call. We accepted it because those two lines were in the entity, which is the layer the refactor is trying to keep free of infrastructure.
- **One uncovered line.** The interface's `NotImplementedError` is the single line in `services/passwords.py` that the suite does not execute, which is why that file reports 98 percent rather than 100.

**Alternatives rejected.** Calling `hashlib.scrypt` directly inside `User`, which is what the earlier phase did: it puts a library signature, a salt policy and a comparison into the entity. A `User` subclass per algorithm: it changes the identity of an entity in order to change an algorithm. A module of free functions with no interface: it leaves nothing for a test to substitute, which is the reason the class exists.

## 3.6 Singleton for the repository registry (a third pattern, not one of the two claimed)

We do not count this as one of the two additional patterns the bonus asks for, and the reason is the honest one: it is a controlled instance per application, not a true process-wide singleton, so the claim would be weaker than the Adapter's. It is still a deliberate design choice, so it is documented here.

**How it is implemented.** `RepositoryRegistry` is built exactly once per application by `build_registry(DATA_DIR)` inside `create_app`, stored on `app.extensions["repositories"]`, and handed out by `repositories.current()`. It owns the single `CsvStore` and the eight repositories, so every request in an application shares one store, one file lock and one data folder.

**Design benefits.**

- **One store, one lock.** `CsvStore` serialises writes with a re-entrant lock. If each repository built its own store, two repositories writing at the same moment would take different locks over the same file. The registry is what makes the lock meaningful.
- **A single construction point.** The data folder is decided once, in the factory, and every repository in the application uses it. There is no second place where a data folder could be chosen.
- **It is a singleton per application, not per process**, which is what allows two apps in one process (two test apps) to have separate data without special-casing tests.

**Trade-offs.**

- **A singleton is global state, and we say so.** The `current()` fallback outside a request is the compromise: it exists for scripts and for tests that call a model directly. In a request, resolution is by app context and the global is never consulted.
- **Reaching for it looks like a global.** A reader who sees `current().workouts` may assume module-level state. The docstring in `registry.py` states the rule: inside a request it resolves the app's own registry.
- **Testing the singleton itself needs two apps.** The test that two applications do not share data has to build two of them, which is exactly what the factory makes cheap.

**Alternatives rejected.** A module-level `store = CsvStore()` configured at import time is the classic singleton and was the Phase 4/5 layout; it makes the data folder a global decision and makes two apps in one process impossible. Passing the registry explicitly through every controller constructor would be purer and would mean threading it through eleven packages and every test.

---

# 4. Updated UML diagrams (required for bonus part 1)

The course requires updated detailed class diagrams and sequence diagrams showing the refactored architecture and the pattern interactions. The figures below are the ones in Design v2; they are repeated here so the report stands on its own.

![Figure 1 — Layers and the rule that keeps them apart](diagrams/fig_layers.png)

**Figure 1. Layers of the refactored application.** View → Controller → Service → Model → Repository → `CsvStore` → files, with the application factory on the side, wiring the configuration, the registry and the blueprints.

![Figure 2 — Application factory, configurations and registry](diagrams/fig_class_app.png)

**Figure 2. Class diagram: the application factory, the three configuration classes and the repository registry.**

![Figure 3 — The eleven domain packages](diagrams/fig_class_blueprints.png)

**Figure 3. Class diagram: the eleven domain packages and the module that registers them.** Green packages are the ones added for the bonus.

![Figure 4 — Repository layer](diagrams/fig_class_data.png)

**Figure 4. Class diagram: the repository layer.** Eight repositories, the abstract base, the single store and the table description.

![Figure 5 — Strategy for goal progress](diagrams/fig_class_strategy_goals.png)

**Figure 5. Class diagram: Strategy family 1, goal progress measurement.**

![Figure 6 — Strategy for the calculators](diagrams/fig_class_strategy_calculators.png)

**Figure 6. Class diagram: Strategy family 2, the health calculators.**

![Figure 7 — Adapter for password hashing](diagrams/fig_class_adapter.png)

**Figure 7. Class diagram: the Adapter for password hashing.** `PasswordHasher` is the target, `ScryptPasswordHasher` the adapter, `hashlib` the adaptee; `User` is the client and sees only the two interface methods.

![Figure 8 — New domains](diagrams/fig_class_new.png)

**Figure 8. Class diagram: the new domains, body measurements and export.**

![Figure 9 — Sequence diagram: export personal records](diagrams/fig_seq_export.png)

**Figure 9. Sequence diagram: UC-29 Export Personal Records (FR-24).** The flow crosses five repositories, the export service, the HTTP response and the file system, and the `alt` frame shows the failure path that guarantees no partial file.

---

# 5. CI/CD coverage evidence (required for bonus part 3)

> ### ⬛ PLACEHOLDER — GitHub Actions coverage screenshot goes here
>
> *Replace this box with the screenshot, keep the caption below it.*
>
> *The numbers the screenshot must show, for reference: **416 passed**, **96.61%** total coverage of 2715 statements, 92 missed, gate at 80.*

**Caption for the screenshot.** The image must show one completed GitHub Actions run of the bonus workflow, taken from the run's own page, and it must be readable without zooming. Specifically it must show, in the same image:

1. **The workflow name and the run** — the workflow file's name and the run number, with the green "Success" check and the branch (the bonus branch, or `main` after the merge) and the commit SHA and message.
2. **The job list** — the test job (and any separate coverage or lint job) each with a green check, so it is visible that the whole workflow passed and not only one step.
3. **The test summary** — the pytest line that reports the number of tests, e.g. `==== 416 passed in 77.30s ====`, the same 416 quoted in §1 of this report.
4. **The coverage table** — the `pytest-cov` `term-missing` output showing the per-file rows for `src/controllers/*` and `src/repositories/*` and the `TOTAL` row, with a total at or above **80%** — the measured total is **96.61%** of 2715 statements, the figure quoted in §1.
5. **The gate step passing** — the step that runs the suite with `fail_under = 80` shown as a passed step, not skipped.
6. **The uploaded artifacts** — the `htmlcov` and `coverage.xml` artifacts the workflow uploads, listed on the run summary, which is the evidence that the report was produced by that run. The same reports are committed under `docs/coverage-report.md` and `evidence/`.

If the screenshot is taken from the step log rather than the run summary, it must include the job's name, the commit it ran on, and the `TOTAL` line of the coverage table in the same frame. A cropped image showing only the percentage is not evidence: it does not say which commit produced it.

## 5.1 What the workflow does

| Step | Purpose |
|---|---|
| Checkout and set up Python | The workflow runs on the bonus commit, not on a developer's machine. |
| Install dependencies | `deployment/requirements.txt`, which now includes `pytest-cov`. |
| Run the suite with coverage | `python -m pytest --cov=src --cov-report=term-missing --cov-report=html --cov-report=xml`. |
| Enforce the gate | `.coveragerc` sets `fail_under = 80`, so the step fails when coverage drops below the threshold. |
| Upload the reports | `htmlcov/` and `coverage.xml` are kept as run artifacts, so the number in the screenshot can be re-checked later. |

---

# 6. Reproducing the evidence

Every number in this report can be reproduced from a clean checkout:

```bash
python -m pip install -r deployment/requirements.txt   # includes pytest and pytest-cov
python -m pytest                                       # the whole suite
python -m pytest --cov=src --cov-report=term-missing   # the coverage table
python -m pytest tests/integration                     # the test-client suite alone
python src/app.py                                      # development server on :5000
gunicorn --chdir src --bind 0.0.0.0:5000 "app:create_app()"
```

The two structural claims can be checked with two commands:

```bash
grep -r "csv" src/controllers          # returns nothing: controllers never touch storage
grep -rn "open(" src/controllers       # returns nothing: no controller opens a file
```

---

# 7. Limitations, and what we do not claim

We would rather state these than have them found in the lab evaluation.

- **The export is a read, not a backup.** It produces a file from the current records and keeps no copy. It cannot be used to restore the application.
- **The repository layer still has one compromise:** the models keep thin class-method wrappers over the repositories, so the controllers call `Workout.for_user` rather than `current().workouts.for_user`. §3.3 explains why; a reader who wants strict purity will call it a leak, and they are not wrong.
- **The `current()` fallback outside a request is module-level state.** It exists for scripts and for tests that call models directly.
- **The registry is a singleton per application, not a process-wide singleton.** If the course expects the classic single-instance singleton, ours is the per-application variant, and the reason is that two test apps must not share data.
- **Coverage is a floor, not a goal.** 80% across controllers and repositories is the requirement; the branches that remain uncovered are mostly `except OSError` paths in domains where the failure is hard to provoke through the test client.
- **Not everything in the SRS use case model is implemented.** UC-11 daily habits, UC-16 and UC-17 reminders, and UC-25 routine import remain out of scope; the SRS marks them as such rather than deleting them.

---

# 8. Where the answers are, for the oral defence

Every member may be asked about any part of the bonus, so this table maps the likely questions to the file that answers them.

| If asked… | Open |
|---|---|
| "Show me a blueprint and how it is registered." | `src/controllers/sharing/__init__.py`, then `src/controllers/__init__.py` |
| "Why is the workouts blueprint called `tracker`?" | §3.1 of this report; `url_for("tracker.history")` in `src/views/templates/workouts/history.html` |
| "Where does the test data folder come from?" | `src/app.py`, the `TESTING` branch; `src/config.py`, `TestingConfig` |
| "Prove the controllers do not touch files." | `grep -r "csv" src/controllers` (§6) |
| "Add a goal type live." | `src/services/goal_progress.py`: a new class plus one entry in `STRATEGIES`, and one in `Goal.TYPES` |
| "Why not an ORM?" | §3.3, "Alternatives rejected" |
| "Where is the 80% gate?" | `.coveragerc`; the workflow in `.github/workflows/`; §5.1 |
| "What does the export do when a file is unreadable?" | Figure 9, the `alt` frame; `src/controllers/export/controller.py` |

---

*End of document — Bonus Report.*
