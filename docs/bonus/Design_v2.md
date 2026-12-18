<div align="center">

**Zewail City of Science, Technology and Innovation**
University of Science and Technology
School of Computational Sciences and Artificial Intelligence

**CSAI 203 — Fall 2026**

**Introduction to Software Engineering**
**Smart Health & Fitness Tracker**

**System Design Document — Version 2.0**

</div>

| | |
|---|---|
| **Team Number** | # *(fill in the Moodle team id before exporting to PDF)* |
| **Team Members** | Youssef Abdelaal 202400563 · Eyad Eslam Ibrahim 202401218 · Eyad Al-Saeed Ahmed 202508209 |
| **Representative** | Youssef Abdelaal — s-youssef.abdelaal@zewailcity.edu.eg |
| **Supersedes** | *Phase 3: Design Document* (`CSAI 203 - Phase 3.pdf`) |
| **Deliverable name** | `CSAI203_Design_v2_TeamID_RepresentativeID.pdf` |
| **Date** | 17 December 2026 |

---

## Document control

| Version | Date | Change |
|---|---|---|
| 1.0 | Phase 3, Fall 2026 | The MVC design of the proposed system: layers, the class diagram with five views, five controllers, ten entity classes and three services, six sequence diagrams, wireframes, and the data design. |
| **2.0** | 17 December 2026 | Updated for the refactored architecture (blueprints, application factory, repository layer with a registry, Strategy) and for the five new requirements FR-21 to FR-25. Adds a layer diagram, four class diagrams of the refactored structure, two class diagrams of the two Strategy families, one class diagram of the Adapter for password hashing, one class diagram of the new domains, and a new sequence diagram for the export flow. Sections 1 and 2 are brought into line with the delivered system; the Phase 3 material that still holds is carried over and said to hold. |

**What this document is for.** The Phase 3 document described a system that did not exist yet: it named classes that were never built (`BodyMetric`, `Reminder`, `UnitConverter`) and it promised a database. This version describes the system that does exist, after the refactor, and states plainly where the delivered code differs from the Phase 3 design. Where a Phase 3 diagram is still accurate, this document says so instead of redrawing it.

---

# 1. Introduction

## 1.1 Purpose

To describe the structure and organization of the project. It translates the requirements defined in the SRS into a design, with an MVC implementation organised into blueprints, built by an application factory, and backed by a repository layer.

Version 2.0 has a second purpose that Phase 3 did not: it is the evidence required for the architecture bonus. The course requires updated class diagrams and at least one new sequence diagram showing the refactored Flask architecture and the patterns of bonus part 1. Section 2 and section 3.1 of this document are written for that purpose as well as for the design itself, so the diagrams and the prose describe the same thing.

## 1.2 Scope

The project is a locally built, standalone web application that helps users organize fitness information: workouts, meals and calories, body measurements, goals and progress, workout routines with sharing, health calculators, and export of the user's own records.

The design covers the whole application at version 2.0: eleven domain packages, one application factory with three configurations, eight repositories behind one registry, two Strategy families, one Adapter for password hashing, and eight CSV files. It does not cover deployment beyond the single gunicorn command in `deployment/README.md`.

## 1.3 Definitions, Acronyms, and Abbreviations

| Term | Definition |
|---|---|
| SRS | Software Requirements Specification. |
| UI | User Interface; the screens and controls through which a user interacts with the application. |
| UML | Unified Modeling Language; a standard modeling language for software structure and behavior. |
| MVC | Model–View–Controller; a design pattern that separates data, presentation and request handling. |
| FR / NFR | Functional Requirement / Non-functional Requirement. |
| Blueprint | A Flask object that groups a set of routes, their endpoint prefix and their templates, registered on the application at start-up. |
| Application factory | A function that builds and returns the application object from a configuration, instead of the application existing as a module-level global. |
| Repository | The class that owns every read and write of one data file and maps its rows to entity objects. |
| Registry | The object that holds one instance of every repository and the single store they share. |
| Strategy | A design pattern in which each variant of an algorithm is its own class behind a common interface, selected at run time. |
| Canonical unit | The unit a value is stored in whatever the user's preference: kilograms for weight, centimetres for length. |

## 1.4 Overview

Section 1 introduces the document. Section 2 presents the architecture: the layers, the factory, the blueprints, the repository layer, the two Strategy families and the Adapter for password hashing. Section 3 presents the detailed design: the class diagram of the new domains, the new sequence diagram for the export flow, the new pages, and the data design. Section 4 states where the delivered system differs from the Phase 3 document and why.

---

# 2. Architectural Design

## 2.1 Architectural approach and the layers

The application is still the MVC application of Phase 3: the same templates, the same routes, the same CSV files and the same validation messages. What changed is how the source is organised inside that MVC shape, and where the file handling lives.

The design is a strict layered stack. Each layer may call the layer below it and no layer may call upward:

![Figure 1 — Layers of the refactored application](diagrams/fig_layers.png)

**Figure 1. Layers and the rule that keeps them apart.** The View renders, the Controller handles HTTP, the Service calculates across records, the Model holds entities and their queries, and the Repository owns every read and write. `CsvStore` is the only class in the system that opens a file.

The rule that makes the layers real rather than a drawing: **only `src/repositories/` may import `csv_store`, and only `csv_store` may open a file.** A controller contains no `open()`, no `csv` import, no column name, and no knowledge that the data is stored in files at all. `grep -r "csv" src/controllers` returns nothing, and that grep is part of the review checklist for every change.

Two consequences are worth stating because they are what the layers buy:

1. **The storage can change without touching a controller.** Every query a controller makes is a method on a repository that returns entity objects. Replacing CSV files with a database means rewriting the repository layer and nothing above it.
2. **A new domain cannot reach into another domain's data.** It gets its own repository from the registry; it cannot read another domain's file directly, because it has no way to open a file.

## 2.2 The application factory and its configurations

`create_app(config_name=None, overrides=None)` in `src/app.py` builds the application in four steps: read the configuration, apply the environment overrides, build the repository registry for that configuration's data folder and store it on the application, then register every domain blueprint.

![Figure 2 — Class diagram of the application factory, the configuration classes and the registry](diagrams/fig_class_app.png)

**Figure 2. The application factory, the three configurations and the registry.** `create_app` instantiates Flask, reads a configuration class by name, builds one `RepositoryRegistry` for that application's data folder, and hands both to the blueprint registration. The three configuration classes differ only in `DEBUG`, `TESTING`, `SECRET_KEY` and `DATA_DIR`.

| | Development | Testing | Production |
|---|---|---|---|
| `ENVIRONMENT` | development | testing | production |
| `DEBUG` | on | off | off |
| `TESTING` | off | on | off |
| `DATA_DIR` | `data/` in the repository | a new temporary folder per app | `DATA_DIR` or `data/` |
| `SECRET_KEY` | development default | fixed test key | required, checked at start-up |

There is no global state coupling. The application is built from a configuration class, not from module-level settings; each application builds its own registry and keeps it on `app.extensions["repositories"]`; two applications in one process therefore have separate data folders and separate stores. The test suite depends on exactly that: every test builds its own application with its own temporary folder, so no test can see another test's data.

The design decision that makes this work in the code as well as on the diagram is that **nothing above the factory knows how the application was configured**. A controller asks `repositories.current()` for its repository and gets the one belonging to the application handling the request.

## 2.3 Domain packages and blueprints

Each domain is one package under `src/controllers/` that owns its blueprint, its URL rules, its navigation entry and its controller class. Adding a domain means adding a folder and one name to `controllers.DOMAINS`; no other controller changes.

![Figure 3 — The eleven domain packages and the module that registers them](diagrams/fig_class_blueprints.png)

**Figure 3. The eleven domain packages.** `controllers/__init__.py` holds the `DOMAINS` tuple and one function that imports each package and calls its `register(app)`. The three green packages are the domains added for FR-22, FR-24 and FR-25.

Two details of this design matter more than they look:

- **The workouts package keeps the blueprint name `tracker`.** The blueprint name is the endpoint prefix, so every `url_for("tracker.history")` in the templates and every URL stayed exactly as it was through the refactor. Renaming it would have been tidier and would have broken every template at once.
- **Navigation is data, not code.** Each package contributes `(order, label, endpoint)` entries to `app.config["NAV"]` and the registration sorts them. A new domain appears in the navigation without editing a shared template.

## 2.4 The repository layer and its registry

Every CSV file has exactly one repository. A repository owns the table description (file name, columns, ID column), the queries for its records, and the mapping between a row and an entity. It returns entity objects, never raw rows, so callers never see a column name.

![Figure 4 — Class diagram of the repository layer and the store](diagrams/fig_class_data.png)

**Figure 4. The repository layer.** All eight repositories are shown with their characteristic queries: `UserRepository`, `WorkoutRepository`, `MealRepository`, `FoodItemRepository`, `GoalRepository`, `RoutineRepository`, `RoutineExerciseRepository` and the new `MeasurementRepository` are the ones a reader needs to follow the rest of this document. All of them extend `CsvRepository` and delegate every read and write to the single `CsvStore`.

Three design rules live in this diagram:

1. **Ordering belongs to the query that produces the collection.** `for_user` returns newest first, `for_user_on` returns the meals of a date, `published` returns the shared collection in a stable order. Ordering used to sit in the models; it now sits where the collection is built.
2. **A repository returns entities, not rows.** `WorkoutRepository.for_user` returns `Workout` objects. That is why a controller can print `workout.activity` without knowing that the column is called `activity`.
3. **The error contract is unchanged.** A read or write failure raises `OSError`, and the controllers catch it exactly as they did before the refactor, so every "temporarily unavailable" message and every "your previous data was kept" path behaves the same.

`CsvStore` writes through a temporary file and `os.replace`, so a failed write cannot leave a half-written file. That property is what lets FR-24 promise that a failed export never delivers a partial file: the read either returns the whole table or raises.

## 2.5 The two Strategy families

The bonus requires at least two additional patterns beyond blueprints, factory and repository. Both of ours are Strategy, applied where the code had a genuine family of variants.

**Strategy family 1 — goal progress.** A goal measures progress in four genuinely different ways, and before the refactor the code branched on the goal type in one growing method. Each variant is now a class with one method, and the map from goal type to strategy is the only place the variants are enumerated.

![Figure 5 — Strategy for goal progress](diagrams/fig_class_strategy_goals.png)

**Figure 5. Strategy family 1: goal progress measurement.** `ProgressPeriod` is the context object: it holds the dates and reads the records once. Each strategy decides what to count. A new goal type is a new class and one entry in `STRATEGIES`; no existing branch is edited.

This also fixed a layering problem. `Goal` used to read `meals.csv` and `workouts.csv` directly. Now the period object asks `Workout.for_user` and `Meal.for_user` for the records, and reads only the kind of record the chosen strategy needs, so a workout goal never touches the meal files and a calorie-intake goal never touches the workouts.

**Strategy family 2 — health calculators.** FR-25 asks for four formulas that share a shape: named inputs in, one number out, with a unit and a reading. They are four strategies behind one interface, and the page asks for a strategy by key.

![Figure 6 — Strategy for the health calculators](diagrams/fig_class_strategy_calculators.png)

**Figure 6. Strategy family 2: the health calculators.** The controller never branches on which calculator was chosen; it looks the strategy up by key and calls `compute`. Adding a fifth calculator (a heart-rate zone, say) is a new class and one entry in `FORMULAS`.

Two Strategy families rather than one is deliberate: the first shows the pattern replacing a branch inside an existing model, the second shows it replacing a branch inside a new page. Both use the same shape — an abstract class with one method, a map of instances, a lookup function — which is what makes the pattern worth having twice.

## 2.6 The Adapter for password hashing

Password hashing is the one place where the application depends on a library function rather than on its own code. `services/passwords.py` puts an interface in front of it: `PasswordHasher` declares `hash(password)` and `verify(password, hashed)`, and `ScryptPasswordHasher` implements both over `hashlib.scrypt` and `hashlib.compare_digest`. `User` asks the interface for a hash and never imports `hashlib`. Swapping the algorithm means writing one more class; a test that wants a cheap hash injects a different adapter.

![Figure 7 — Adapter for password hashing](diagrams/fig_class_adapter.png)

**Figure 7. The Adapter for password hashing.** `User` is the client and holds a `PasswordHasher`; `ScryptPasswordHasher` is the adapter; `hashlib.scrypt` is the adaptee, whose signature (`password, salt, n, r, p`, returning bytes) is nothing like the two methods the model wants.

**Why an Adapter rather than a second Singleton.** The other pattern the course names is Singleton, which the registry already uses, and it is the weaker claim: the registry is one instance per application, built by the factory, not one per process. The Adapter is unambiguous. An incompatible interface is wrapped behind the two methods the domain wants, and the model depends on the wrapping rather than on the library.

**Cost.** One more file and one more hop for a two-line operation, and the interface's `NotImplementedError` is the single line in `services/passwords.py` that the suite does not cover.

---

# 3. Detailed Design

## 3.1 Class diagram of the new domains

The three new domain packages follow the same shape as the eight that already existed: a view class, a controller, a model or service, a repository where the domain stores data, and the file the repository owns. Figure 8 shows the two domains that change stored data, body measurements and export, plus the page-level parts of the calculators.

![Figure 8 — Class diagram of the new domains](diagrams/fig_class_new.png)

**Figure 8. The new domains.** `MeasurementController` reaches its data through the `Measurement` model and `MeasurementRepository`; `ExportController` has no model of its own, because an export is a read across five repositories and nothing is stored, so the work sits in `RecordExport`. The calculators appear in Figure 6, since their structure is a Strategy family rather than a domain of data.

| Class | Responsibility | Notes |
|---|---|---|
| `MeasurementView` | Render the measurement page and the form. | Takes the history, the trend series and the chosen measurement; no logic. |
| `MeasurementController` | Four routes: list, create, edit, delete. | Validates the date and the ranges, converts through `services/units.py`, catches `OSError`; the chart series comes from `services/measurement_trend.py`. |
| `Measurement` | One measurement record; class methods for the queries. | No file handling: every query delegates to the repository. |
| `MeasurementRepository` | Every read and write of `measurements.csv`. | `for_user` (newest first), `latest_by_date`, `add`, `delete`. |
| `ExportView` | Render the export page; build the download response. | The response carries the content type and the file name. |
| `ExportController` | Two routes: the page and the download. | Authenticates, calls the service, catches `OSError` before any byte is sent. |
| `RecordExport` | Assemble the rows and build the CSV text. | Reads through five repositories; converts measurements to the user's units; returns text, never a file. |
| `CalculatorController` | The page and the calculation. | Looks the strategy up by key; never branches on which calculator was chosen. |

## 3.2 Sequence diagrams

### 3.2.1 New sequence diagram — UC-29 Export Personal Records (FR-24)

This is the sequence diagram added in version 2.0. It was chosen because it is the only flow that crosses five repositories, a service, an HTTP response and the file system in one request, so it shows the layering doing real work rather than a controller passing a form to a model.

![Figure 9 — Sequence diagram of the export flow](diagrams/fig_seq_export.png)

**Figure 9. Sequence diagram for UC-29 Export Personal Records.** Solid arrows are calls, dashed arrows are returns. The `alt` frame is the failure path: a read error abandons the export before anything is sent.

| Field | Value |
|---|---|
| **Use case** | UC-29 Export Personal Records (FR-24) |
| **Actors** | Registered User (primary); File System (secondary) |
| **Description** | A signed-in user asks for a copy of their records. `ExportController` authenticates the session and calls `RecordExport`, which reads the user's workouts, meals and their food items, goals and body measurements through five repositories, assembles one row per record, converts measurement values to the user's unit system, and builds the CSV text in memory. The controller wraps the text in a download response and the browser saves it. Nothing is stored by the application. |
| **Data** | The user's id; the user's unit system; the records in `workouts.csv`, `meals.csv`, `food_items.csv`, `goals.csv` and `measurements.csv`; the current date for the file name. |
| **Stimulus** | The user opens the export page and asks for the file. |
| **Response** | A CSV download named `sw203-<userId>-<date>.csv` with a header row and one row per record, or an error message with no file. |
| **Comments** | Only the signed-in user's records are read: every repository call takes `user_id` as its first argument. A read failure raises `OSError` before the response is built, so a partial file can never reach the user. Related requirement: FR-24; related use case: UC-29. |

### 3.2.2 The Phase 3 sequence diagrams, and what changed

The six sequence diagrams of Phase 3 still describe the same flows, but two of their lifelines have changed names: `CsvStore` was reached from a model and is now reached from a repository, and the flat controllers (`TrackerController`, `MealController`, …) are now per-domain controllers registered on blueprints. The table records the mapping so that a reader of the old document is not left comparing names that no longer exist.

| Phase 3 diagram | Flow | Still accurate? | What changed in the delivered code |
|---|---|---|---|
| 1 | Register a new account | Yes | `AuthController` now lives in `controllers/auth/`; the password hash and the duplicate-email check go through `UserRepository` and `User`. |
| 2 | Record a workout with a calorie estimate | Yes | `HealthCalculator` is unchanged; `Workout.create` delegates to `WorkoutRepository.add`. |
| 3 | Record a meal and update the daily total | Yes | `Meal.daily_total` and the daily total line now share `services/nutrition.py`, so four pages report the same number. |
| 4 | Manage goals | Yes | `Goal.progress` now asks a Strategy instead of branching on the goal type (Figure 5). |
| 5 | View progress | Yes | `ProgressData` reads the day's intake from `services/nutrition.py` instead of recomputing it. |
| 6 | Export a workout file | Superseded | Replaced by Figure 9: the export now covers the user's whole record set, not one routine. |

## 3.3 UI/UX design — the new pages

The three new pages follow the layout of the existing ones: the same navigation, the same flash messages, the same table styling, and one small stylesheet per feature so that three people can work on three pages without editing the same file.

**Measurements page (`/measurements`).** A form at the top with a date, a weight, and optional waist, chest and hip fields, each with its unit label. Below it, the trend chart for the chosen measurement, drawn as server-rendered bars with the dates on the axis and the unit in the title. Below that, a table of the exact values behind the chart, and below that the full history, newest first, with a delete action per row. The measurement to chart is a row of links, one per measurement that has values.

**Export page (`/export`).** A short statement of what the file contains, a table of how many records of each kind the user has, the file name the download will use, and one button. When the user has no records, the button is replaced by a sentence saying there is nothing to export. The page never shows a progress bar, because the export is a single request.

**Calculators page (`/calculators`).** Four cards, one per calculator, each with its own form. The inputs are pre-filled from the profile, and changing them does not change the profile. Each result appears in its card with its unit, its reading (the BMI category), the formula's name, and the disclaimer. The disclaimer is not dismissible and appears on every result, because the whole page produces estimates.

**Unit labels everywhere.** Wherever a measurement appears, the label comes from `services/units.py` rather than from the template. That is what keeps "72.0 kg" and "158.7 lb" from appearing on the same page.

## 3.4 Data design

### 3.4.1 Storage model

The system stores its data in plain CSV files inside one data folder on the computer that runs the application, so it works fully offline. Every file starts with a header row that names its columns. `CsvStore` reads, appends, updates and deletes rows, and creates the next ID for each new row. All values are stored as text and converted to the types in the data dictionary when they are loaded. Body measurements and weights are stored in the base units (kg and cm) and converted for display only.

| File | One row is | Repository |
|---|---|---|
| `data/users.csv` | A registered user, their profile and their unit system | `UserRepository` |
| `data/workouts.csv` | A logged workout | `WorkoutRepository` |
| `data/meals.csv` | A logged meal | `MealRepository` |
| `data/food_items.csv` | A food item inside a meal | `FoodItemRepository` |
| `data/goals.csv` | A fitness or nutrition goal | `GoalRepository` |
| `data/routines.csv` | A workout routine (own, published, or copied) | `RoutineRepository` |
| `data/routine_exercises.csv` | An exercise inside a routine | `RoutineExerciseRepository` |
| **`data/measurements.csv`** | **A body measurement for one date** | **`MeasurementRepository`** |

### 3.4.2 Data dictionary additions

`data/measurements.csv`: `measurementId` (int, primary key), `userId` (int, foreign key to `users.csv`), `date` (date, `YYYY-MM-DD`, not in the future), `weightKg` (float), `waistCm` (float), `chestCm` (float), `hipsCm` (float). Any of the four measurement columns may be empty, but at least one must be present for a row to exist.

`data/users.csv`: the `units` column (str) already existed in Phase 3 and was never read. From version 2.0 it holds `metric` or `imperial` and is the only place the preference is stored.

No other file changes. FR-23 adds a query over `routines.csv`, and FR-24 reads five files, but neither adds or renames a column, which is why the data folder of an earlier release still loads.

## 3.5 Deviations from the Phase 3 design document

| Phase 3 said | The delivered system does | Why |
|---|---|---|
| A local database (SSMS / MySQL) | CSV files behind a repository layer | The course requires offline operation with no server; the repository layer is what keeps the door open for a database later. |
| `BodyMetric`, `DailyHabit`, `Reminder`, `LibraryWorkout`, `UnitConverter` classes | `Measurement` exists (FR-22); the others do not; unit conversion is a module of functions | Daily habits, reminders and the routine library were never in the requirements of the delivered release; `UnitConverter` as a class had no state and became `services/units.py`. |
| Method names in camelCase (`loginPage`) | snake_case (`login_page`) | Python convention; the data dictionary still uses the column names from Phase 3. |
| `Workout.estimate()` | `HealthCalculator.estimate_calories()` | The estimate is a calculation over an activity, a duration and a weight; it does not belong to a saved workout. |
| Five controllers, five views | Eleven domain packages, each with its own controller and view | The blueprint refactor; each package owns one area and one navigation entry. |
| Sequence diagram 6 exports one routine | The export covers the user's whole record set (Figure 9) | FR-24: a user's reason to export is to take their data out, not one routine. |

---

# 4. Conclusion

## 4.1 Summary

The system is a local web application in which a browser interface talks to a Python Flask application organised as eleven domain packages, built by an application factory from one of three named configurations, backed by a repository layer that owns every file access, served by two Strategy families for the calculations that have variants, and with password hashing kept behind an Adapter.

The MVC separation of Phase 3 is intact: presentation, request handling and domain logic are still separate, and the class diagram of the new domains (Figure 8) looks like the class diagrams of the old ones, which is the point. What the refactor added is a set of boundaries that can be tested: a controller that cannot open a file, an application that can be built twice in one process without sharing data, and a calculation whose variants can be added without editing a branch.

## 4.2 What the diagrams in this document establish

- Figures 1 and 3 show the two structural patterns the bonus asks for: layers that only call downward, and one package per domain with its own blueprint.
- Figure 2 shows the factory, the three configurations and the registry, including the fact that the registry is per application and not a module global.
- Figure 4 shows the repository layer with its eight repositories and the single store, and states the rule that no other layer may open a file.
- Figures 5 and 6 show the two Strategy families, each with its abstract class, its concrete variants and the map that selects between them.
- Figure 7 shows the Adapter for password hashing: `PasswordHasher` as the target, `ScryptPasswordHasher` as the adapter, `hashlib.scrypt` as the adaptee.
- Figures 7 and 8 show the new domains and the export flow, which is where the layers, the repositories and the response meet.

---

## 4.3 Note on figure sizes

The diagrams are rendered at 150 dpi and are intended to be placed at full width. Figures 1, 4, 5 and 9 are between 14 and 19 inches wide and are best placed on a landscape page; Figures 2, 3, 6, 7 and 8 fit a portrait page at 6.5 inches with their labels at 7 pt or larger. Each figure's source file sits next to its PNG in `diagrams/`, so any figure can be widened or split before the PDF is exported.

---

*End of document — Design version 2.0.*
