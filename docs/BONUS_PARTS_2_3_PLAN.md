# Bonus parts 2 and 3: the plan

Part 1 (blueprints, application factory, repository pattern, Strategy) is in this zip.
This is what the remaining two parts involve in *this* codebase, and the order to do it in.

---

## Part 2: Requirements evolution (SRS v2, 20 → 25 requirements)

### The five new requirements

Chosen so that each one is implementable in the existing offline, CSV-backed design, and
each one exercises the architecture from part 1 (a new domain package, a new repository or
a new strategy) rather than bolting a page onto an existing one.

| ID | Requirement | Where it lands | Why it fits |
|---|---|---|---|
| FR-21 | Choose metric or imperial units; every weight, height and distance shown in the chosen system | `auth` (profile) + a new `services/units.py` formatting helper used by the views | `users.units` already exists in `users.csv` and is never used, so no migration |
| FR-22 | Log body measurements (weight, waist, chest, hips) per date and chart the trend | new `measurements` domain package + `measurements.csv` + `MeasurementRepository` | The one new stored entity, so it proves the repository/factory pattern for new data |
| FR-23 | Search and filter shared routines by title and creator | `sharing` domain + one new query on `RoutineRepository` | Smallest change, and it proves a domain can grow a query without touching others |
| FR-24 | Export the signed-in user's own records as one CSV file | new `export` domain + `services/export.py`, download response | Cross-cutting read of five repositories; no new storage |
| FR-25 | A calculators page: BMI, BMR, TDEE, one-rep max | new `calculators` domain + `services/calculators.py` with one Strategy per formula | Pure functions, and the natural second use of the Strategy pattern |

Not chosen: goal reminders. They need a scheduler or a background worker, which an offline
single-process application does not have; it would be the one requirement the deployment
model cannot honestly support.

### The documents

1. **SRS v2.** Add FR-21 to FR-25 in the same style as FR-01 to FR-20: description,
   priority, inputs, processing, outputs, error scenarios, and the traceability row. Update
   the requirements count to 25, the traceability matrix (25 rows, each pointing at a
   controller, a repository/service and a test file), and the "not implemented" list, which
   loses unit switching, the calculators and body measurements.
2. **Two use case diagrams.** (a) The overall diagram for the whole system with the five new
   use cases added and the existing ones grouped by actor. (b) One domain diagram for the
   two data-changing areas that are new (measurements and export) showing the actor, the use
   cases and their `«include»`/`«extend»` links. Draw both in draw.io and export PNG + the
   editable source into `docs/`.
3. **IEEE-style use case descriptions**, one page each for FR-21 to FR-25: actors,
   preconditions, postconditions, main success scenario (numbered), alternate flows
   (validation failure, no data, another user's record, storage failure), and the
   requirement and test each flow maps to.
4. **Updated design document.** Add the package diagram from `ARCHITECTURE.md`, a class
   diagram per new domain (controller, service, repository, model, and the CSV columns),
   and one more sequence diagram. The best one to add is **FR-24 export**: it is the only
   flow that crosses five repositories, a service, the response and the filesystem, so it
   shows the layering doing real work. (A unit-switch sequence diagram would be mostly
   view rendering.)
5. **Implementation**, with at least four new tests per requirement (aim for five or six):
   the existing pattern is one test file per requirement, and every alternate flow in the
   use case description gets a test.

### Order of work

1. SRS v2 text and traceability matrix (everything else refers to it).
2. Use case diagrams and use case descriptions (they come straight from the SRS text).
3. Design document update, including the new sequence diagram.
4. Implement in this order, smallest first, so the pattern is proven before the big one:
   FR-23 (one query, one form field), FR-25 (pure functions, no storage), FR-21 (touches
   every page that prints a measurement, so it goes behind one helper and needs regression
   tests on the existing pages), FR-24 (cross-repository read), FR-22 (new CSV, new domain,
   chart series).
5. Re-run the whole suite after each requirement; the 129 existing tests must stay green,
   and part 3's coverage gate applies from here on.

Checklist for each new domain, from part 1: a package under `controllers/`, one line in
`controllers.DOMAINS`, a repository in `repositories/` plus a field on `RepositoryRegistry`,
a model in `models/`, a view class and templates in `views/`, tests in `tests/`.

---

## Part 3: `test_client` integration suite, 80% coverage, CI evidence

### Where the code stands (measured, not guessed)

`python -m pytest --cov=src --cov-report=term-missing`, 129 tests:

| Area | Coverage |
|---|---|
| **Total** | **91%** (1952 statements, 169 missed) |
| `repositories/` | 96-100% (only the `to_float`/`to_int` edge branches are missed) |
| `controllers/sharing` | 76% |
| `controllers/workouts` | 81% |
| `controllers/goals`, `controllers/routines` | 83% |
| `controllers/meals` | 85% |
| `controllers/auth` | 86% |
| `services/`, `models/`, `views/` | 91-100% |

So the 80% target is already met overall. What part 3 still needs is the suite that *earns*
it: organised integration tests through `test_client`, a gate in CI, and evidence. The
gaps are almost entirely the `except OSError` branches (storage failure) and a few
validation branches, which the current tests only cover for two of the eight domains.

### What to build

1. **`tests/integration/`**, one module per domain (`test_auth_routes.py`, ...), sharing a
   `conftest.py` with fixtures: an empty app, a logged-in user with a complete profile, a
   user with a week of workouts, meals, goals and routines, a second user with a published
   routine, and a helper that asserts a redirect plus the flash message.
2. **A route inventory test** that walks `app.url_map`: every rule must answer (200, or 302
   to the login page when anonymous, or 400 for a POST with no body). It fails when a route
   is added later with no test, which keeps coverage honest as part 2 adds domains.
3. **Per-domain flows**: happy path, validation error, another user's record, a record that
   does not exist, and a storage failure (`monkeypatch` on the repository method to raise
   `OSError`). The storage-failure case is the one that lifts the weakest modules; it is the
   same seam the existing `test_progress` uses on `Workout.for_user`.
4. **Repository tests** against a `tmp_path` store: mapping round-trips (row → entity →
   row), the ordering of `for_user` / `for_user_on` / `published`, `replace_for_routine`,
   `delete_for_meal`, and the `to_float` / `to_int` edge values.
5. **Factory and config tests**: `create_app("testing")` gives an isolated folder, two apps
   do not share data, production refuses the development secret, an unknown name raises,
   environment overrides win, and `NAV` holds the eight domains in order.
6. **Coverage gate**: `pytest-cov` with a `.coveragerc` (`source = src`,
   `fail_under = 80`, templates and static omitted) and
   `--cov-report=term-missing --cov-report=html --cov-report=xml`.
7. **CI evidence**: a step in `.github/workflows/ci.yml` that runs the suite with coverage
   and fails under 80%, uploads `htmlcov/` and `coverage.xml` as artifacts, and a
   `docs/coverage-report.md` with the summary table and the run log, in the same spirit as
   the phase 5 `evidence/` folder. Since nothing is pushed to the repository, produce the
   evidence locally (log, HTML report, XML) and keep it in `evidence/` until he pushes.

### Order of work

1. Integration fixtures and the route inventory test (cheap, and immediately shows gaps).
2. Domain flow tests, weakest first: sharing, workouts, goals, routines, meals, auth,
   progress, summary.
3. Repository and factory/config tests.
4. Coverage configuration and the 80% gate; aim for 85-90% overall with a buffer, and no
   module below 80%.
5. CI step, artifacts, and `docs/coverage-report.md`.
