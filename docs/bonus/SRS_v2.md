<div align="center">

**Zewail City of Science, Technology and Innovation**
University of Science and Technology
School of Computational Sciences and Artificial Intelligence

**CSAI 203 — Fall 2026**

**Introduction to Software Engineering**
**Smart Health & Fitness Tracker**

**Software Requirements Specification — Version 2.0**

</div>

| | |
|---|---|
| **Team Number** | # *(fill in the Moodle team id before exporting to PDF)* |
| **Team Members** | Youssef Abdelaal 202400563 · Eyad Eslam Ibrahim 202401218 · Eyad Al-Saeed Ahmed 202508209 |
| **Representative** | Youssef Abdelaal — s-youssef.abdelaal@zewailcity.edu.eg |
| **Supersedes** | `CSAI203_SRS_Team#_202400563.pdf` (version 1.0, Phase 1) |
| **Deliverable name** | `CSAI203_SRS_v2_TeamID_RepresentativeID.pdf` |
| **Date** | 17 December 2026 |

---

## Document control

| Version | Date | Change | Author |
|---|---|---|---|
| 1.0 | Phase 1, Fall 2026 | The 20 functional requirements of the delivered system (FR-01 to FR-20), the use case model, the conceptual class model and the non-functional requirements. | The team |
| **2.0** | 17 December 2026 | Adds FR-21 to FR-25 for the post-release evolution (bonus part 2), two new use case diagrams, five IEEE use case descriptions, and a traceability matrix covering all 25 requirements. Sections 1 to 2 are updated to match the wider scope; everything else from version 1.0 is carried over unchanged. | The team |

**How to read this document.** Requirements FR-01 to FR-20 are unchanged from version 1.0 and are summarised in section 3.1.1 by title and status only; their full text is in version 1.0. The five new requirements are written in full in section 3.1.2 in the same form as the originals, with the two additions the evolution required: an explicit **Priority** and an explicit **Inputs / Processing / Outputs** breakdown. The use case model in section 3.2 now covers the whole system at version 2.0, including the use cases the new requirements realise.

---

# 1. Introduction

## 1.1 Purpose

The purpose of this Software Requirements Specification (SRS) is to define the functional and non-functional requirements of the Smart Health & Fitness Tracker application. It provides a clear and consistent description of the system's objectives, scope, features, and expected behavior. This document serves as a reference for the project's design, implementation, and testing phases, ensuring that all team members share a common understanding of the system requirements.

Version 2.0 exists because the system changed after it was released. The five requirements added here were selected after the Phase 5 delivery, when the team refactored the application into blueprints, an application factory and a repository layer, and then needed a set of features that would test that architecture rather than sit beside it. The document therefore also records what a change of this size costs: which earlier use cases are now realised by new ones, which parts of the data model grow, and what the traceability matrix looks like at 25 requirements.

## 1.2 Scope

The Smart Health & Fitness Tracker is a wellness application designed to help users monitor their daily physical activities and nutritional intake, establish personalized goals, and track their progress over time. The system aims to support healthier lifestyle habits by providing users with an organized way to manage their fitness and nutrition information.

The application provides the following main capabilities:

- **User Account and Profile Management:** users create accounts, log in and out, and manage their personal information, including the unit system their measurements are shown in.
- **Workout Tracking:** users record workouts, view their workout history, edit or delete workout records, and see estimated calories burned.
- **Nutrition and Calorie Tracking:** users manually record meals and food items, specify quantities and calorie values, and monitor daily calorie intake against their goals.
- **Body Measurement Tracking:** users record weight, waist, chest and hip measurements over time and see the trend.
- **Goal Setting and Progress Monitoring:** users establish customizable goals, and view daily summaries and progress charts over different periods.
- **Workout Routine Sharing:** users create workout routines, publish them for other users to view, search the published collection, and save copies of shared routines for personal use.
- **Health Calculators:** users calculate BMI, BMR, TDEE and a one-repetition maximum from their own figures.
- **Personal Data Export:** users export their own records as a single CSV file they can open elsewhere.

The system focuses on personal wellness and fitness tracking. It is not intended to provide medical diagnoses, replace professional medical advice, or deliver clinical treatment. Every calculated value (calories burned, BMI, BMR, TDEE, one-rep maximum) is an estimate shown with a disclaimer.

## 1.3 Definitions, Acronyms, and Abbreviations

The following terms and abbreviations are used throughout this document.

| Term | Definition |
|---|---|
| SRS | Software Requirements Specification: a document describing the requirements of a software system. |
| UI | User Interface: the screens and interactive elements through which users interact with the application. |
| UML | Unified Modeling Language: a standard modeling language used to represent software systems and their behavior and structure. |
| Functional Requirement (FR) | A requirement specifying a function or behavior that the system must provide. |
| Non-Functional Requirement (NFR) | A requirement specifying a quality attribute, performance expectation, or constraint of the system. |
| Workout | A physical activity session recorded by a user. |
| Workout Routine | An organized collection of exercises intended to form a workout plan. |
| Calorie Intake | The estimated number of calories consumed through food and meals. |
| Calories Burned | An estimate of the energy expended during physical activity. |
| Goal | A target established by a user to support personal fitness or nutrition objectives. |
| Progress Chart | A graphical representation of recorded activity, nutritional intake, or progress toward a goal. |
| **Body measurement** | A weight, waist, chest or hip value recorded by a user for one date. |
| **Unit system** | The system of units a user chooses for display: metric (kg, cm) or imperial (lb, in). |
| **Canonical value** | A stored value in the system's base units. Every weight is stored in kilograms and every length in centimetres, whatever the user's unit system. |
| **Strategy** | A design pattern in which each variant of an algorithm is a class with a common interface, chosen at run time instead of branched on. |
| **Repository** | The one class per data file that owns every read and write of that file and maps rows to entities. |
| **Export** | A single CSV file containing a user's own records, produced on request and never stored by the system. |

## 1.4 References

The following references provide guidance for preparing and structuring this Software Requirements Specification (SRS):

1. ISO/IEC/IEEE, *ISO/IEC/IEEE 29148:2018 — Systems and Software Engineering — Life Cycle Processes — Requirements Engineering.* Available at: https://www.iso.org/standard/72089.html
2. Object Management Group (OMG), *OMG Unified Modeling Language (OMG UML), Version 2.5.1*, December 2017. Available at: https://www.omg.org/spec/UML/2.5.1/
3. Mohamed Sami Rakha, *Introduction to Software Engineering (CSAI 203), Course Project — Fall 2026*, course project instructions.
4. IEEE, *IEEE Std 830-1998 — Recommended Practice for Software Requirements Specifications* (the use case description format in section 3.2.3 follows its "use case" convention).
5. Mifflin, M. D., St Jeor, S. T., et al., "A new predictive equation for resting energy expenditure in healthy individuals", *American Journal of Clinical Nutrition*, 51(2), 1990 — the BMR formula used by FR-25.
6. Epley, B., *Poundage Chart*, Boyd Epley Workout, 1985 — the one-repetition-maximum formula used by FR-25.

## 1.5 Overview

This document is organized into four main sections. Section 1 introduces the purpose, scope, terminology, and references of the project. Section 2 provides an overall description of the system, including its context, major functions, users, operating environment, constraints, documentation, and assumptions. Section 3 specifies the detailed functional and non-functional requirements, the use case model and its descriptions, and the traceability from requirements to design and tests. Section 4 contains supplementary information: the data dictionary additions, the glossary, and the change log.

---

# 2. Overall Description

## 2.1 Product Perspective

The Smart Health & Fitness Tracker is a standalone web application for tracking health and fitness data. It does not belong to a larger product system and does not replace an existing system. It runs locally on the user's device and stores its data there, so it works without an internet connection. The only exchange with the outside world is file based: a user can export their own records as a CSV file (FR-24), and workout routines are shared inside one installation through the published-routine collection (FR-18 to FR-20).

Version 2.0 does not change this perspective. The new requirements were chosen so that they fit it: every one of them is implementable with the same Flask application, the same CSV files and no network access. The one capability that was considered and rejected for that reason is goal reminders, which would need a scheduler or a background worker that a single-process offline application does not have.

## 2.2 Product Functions

The main functions of the system at version 2.0 are:

1. **User Account and Profile Management:** create accounts, log in and out securely, and manage personal profile information, including the preferred unit system, to support a personalized tracking experience.
2. **Workout Tracking:** record physical activities, maintain a history of completed workouts, manage existing workout records, and view estimated calories burned during exercise.
3. **Nutrition and Calorie Tracking:** record meals and food items manually, specify quantities and calorie values, and monitor daily calorie consumption against a daily target.
4. **Body Measurement Tracking:** record weight and body measurements for a date, review the recorded history, and see how the measurements change over time.
5. **Personalized Goal Management:** establish and customize fitness and nutrition goals according to personal objectives.
6. **Progress Monitoring and Visualization:** daily summaries and graphical representations of workout activity, calorie intake, body measurements and progress toward established goals over selected periods.
7. **Workout Routine Management and Sharing:** create and organize workout routines, publish them for other users to view, search and filter the published collection, and save copies of shared routines for personal use.
8. **Health Calculators:** calculate BMI, BMR, TDEE and a one-repetition maximum from the user's own figures, with the formula and the disclaimer shown next to each result.
9. **Personal Data Export:** produce one CSV file of the user's own records on request.

Together, these functions provide an integrated wellness tracking experience that helps users organize their fitness and nutrition records, understand their progress, and maintain awareness of their personal goals. The system is intended to support general wellness and fitness management rather than provide medical diagnosis or treatment.

## 2.3 User Classes and Characteristics

The system has one user class: a person who registers, logs in, and tracks their own meals, workouts, body measurements, and other daily data. All users have the same permissions, and there is no administrator role. A user's fitness level does not change what they can do in the system. No technical or fitness knowledge is required, because the interface guides the user through each task.

The system also has one internal actor, **the System**, which performs actions the user does not trigger directly: it estimates calories burned when a workout is saved (UC-07), converts units for display (UC-12), and calculates health metrics on request (UC-13, UC-14).

Version 2.0 adds no user class. A visitor who has not registered is still only able to register and log in; every new use case requires a signed-in user, because every one of them reads or writes that user's own records.

## 2.4 Software Stakeholders

The system has mainly three groups of stakeholders.

- **End users:** anyone who wants to track meals, workouts, body measurements or other daily data. They are mainly interested in entering data easily and reviewing their progress over time. Version 2.0 adds two things this group asked for: units they understand (FR-21) and a way to take their data out of the application (FR-24).
- **The development team:** the three students who design, build, test, and maintain the system. They need clear and consistent requirements to guide their work, and after the refactor they need requirements that exercise the new architecture rather than bypass it.
- **Gym coaches and gyms:** they use the application to create routines for their clients and to follow their progress. For them the shared-routine search (FR-23) matters more than any other new feature, because the published collection grows past the point where scrolling it is useful.

## 2.5 Operating Environment

The system runs as a web application, so any device with a modern web browser can use it. The server side is written in Python using the Flask framework and runs locally, with no external server or internet connection required. Data is stored in CSV files inside one data folder on the machine that runs the application. There are no special hardware requirements beyond a device that can run a browser.

## 2.6 Design and Implementation Constraints

- **Technology:** the implementation uses Python and Flask, since these are the tools taught in the course.
- **Offline operation:** the system works without an internet connection, so it does not depend on external APIs or online services. This is why FR-24 produces the file itself instead of sending the data to an external service, and why the calculators in FR-25 are local formulas.
- **Units:** users can choose their preferred unit system (metric or imperial) at any time, and the system converts values correctly. Storage stays in the base units so a change of preference never rewrites stored data.
- **Calculation accuracy:** health calculations such as BMR, TDEE and calories burned use named, published formulas, and the system states which formula it used next to each result.
- **Disclaimers:** the system must show clear disclaimers stating that its results are estimates for general information and are not medical advice.
- **Single-user process:** the application is a single local process over plain CSV files. Requirements that need scheduling, background work or concurrent multi-user editing are out of scope, which is why goal reminders were not added in version 2.0.

## 2.7 User Documentation

The system comes with the following help material:

- A FAQ that answers common questions about using the system.
- In-app help text and tooltips on the main screens, including a one-line explanation of each calculator and each unit label.
- The README file in the GitHub repository covering installation and how to run and use the application.
- Tutorials that walk a new user through the main tasks, such as logging a workout, setting a goal, and exporting their records.

## 2.8 Assumptions and Dependencies

Assumptions:

- The system calculates results from the data the user enters. It checks that the data is valid (a date is a date, a weight is a number in range) but not whether it is realistic; the user is responsible for entering correct values.
- Users have a device with a modern web browser, and the machine running the application has Python installed.
- The device clock is correct, because goals, measurements and exports depend on dates.
- Workouts and routines are shared by exchanging exported files or through one installation's published collection, not through an online service.
- **A user's unit preference describes display only.** Every stored value is metric, so a user who switches from metric to imperial and back sees the same numbers they started with.
- **An export is a snapshot.** A file exported on one day does not change when the records change; the system keeps no copy of the file it produced.

Dependencies:

- The CSV files in the data folder, described in section 4.1. If a file is missing, the application creates it with a header row when it first writes to it.
- The user's own records. Every new requirement in version 2.0 reads or writes only the records of the signed-in user, and none of them depends on another user's data except FR-23, which reads published routines only.

---

# 3. Specific Requirements

## 3.1 Functional Requirements

The following functional requirements define the expected behavior of the Smart Health & Fitness Tracker. Each requirement specifies a unique system function, its detailed behavior, relevant alternative scenarios or error conditions, and the expected outcome. These requirements serve as a reference for the system's design, implementation, and testing.

### 3.1.1 Requirements carried over from version 1.0 (FR-01 to FR-20)

These twenty requirements are unchanged in wording and behaviour from version 1.0. They are listed here for reference and for the traceability matrix in section 3.3; the full text of each is in version 1.0 of this document.

| ID | Requirement | Area | Status at v2.0 |
|---|---|---|---|
| FR-01 | User Registration | Account and profile | Delivered |
| FR-02 | User Login and Logout | Account and profile | Delivered |
| FR-03 | View and Update Personal Profile | Account and profile | Delivered (extended by FR-21) |
| FR-04 | Record a Workout | Workout tracking | Delivered |
| FR-05 | View Workout History | Workout tracking | Delivered |
| FR-06 | Edit or Delete a Workout | Workout tracking | Delivered |
| FR-07 | Estimate Calories Burned During Workouts | Workout tracking | Delivered |
| FR-08 | Record Meals and Food Items | Nutrition | Delivered |
| FR-09 | View and Manage Meal History | Nutrition | Delivered |
| FR-10 | Calculate Daily Calorie Intake | Nutrition | Delivered |
| FR-11 | Set and Monitor a Daily Calorie Target | Nutrition | Delivered |
| FR-12 | Create and Customize Fitness Goals | Goals and progress | Delivered |
| FR-13 | Update and Manage Goals | Goals and progress | Delivered |
| FR-14 | View Progress Charts | Goals and progress | Delivered |
| FR-15 | View Daily Health and Fitness Summary | Goals and progress | Delivered |
| FR-16 | Create a Workout Routine | Routine sharing | Delivered |
| FR-17 | Edit or Delete a Workout Routine | Routine sharing | Delivered |
| FR-18 | Publish and Unpublish Workout Routines | Routine sharing | Delivered |
| FR-19 | Browse and View Shared Workout Routines | Routine sharing | Delivered (extended by FR-23) |
| FR-20 | Save a Copy of a Shared Workout Routine | Routine sharing | Delivered |

Two of these requirements are now partly realised by a new one: FR-03's profile page gains the unit-system choice of FR-21, and FR-19's shared collection gains the search and filter of FR-23. In both cases the earlier requirement still holds as written; the new requirement adds behaviour to the same page.

### 3.1.2 New requirements in version 2.0 (FR-21 to FR-25)

The five requirements below extend the system after its release. Each is written in the form used by version 1.0 — a description, the alternative scenarios and error conditions, and the expected outcome — with three additions that the evolution work needed: an explicit **Priority** (MoSCoW), and explicit **Inputs**, **Processing** and **Outputs** so that the design and the tests have something unambiguous to work from.

---

#### F. Personalisation and Body Data

**FR-21 — Choose the Unit System**

| | |
|---|---|
| **ID** | FR-21 |
| **Title** | Choose the unit system used for measurements |
| **Priority** | **Must have** — without it every number in the application is in units half the intended users do not use, and the profile field for it already exists and is ignored. |
| **Traces to** | UC-26 Choose Unit System; tests in `tests/test_units.py` |

**Description.**

The system shall allow an authenticated user to choose the unit system in which measurements are presented, either metric (kilograms and centimetres) or imperial (pounds and inches), and shall store that choice with the user's account. Every weight, height and length the system displays — on the profile page, the measurement history and its trend, the workout calorie estimate, the calculators, the goal progress and the exported file — shall be shown in the chosen system, with the matching unit label. Every value the user enters shall be interpreted in the chosen system. Values shall continue to be stored in the system's base units, kilograms and centimetres, so that changing the preference changes presentation only and never rewrites stored data. A change of preference shall take effect on every page immediately after it is saved.

**Inputs.**

- The user's choice of unit system, from the profile form: `metric` or `imperial`.
- Numeric values the user enters in the chosen system: weight, height, waist, chest, hips, and the body weight used by a calorie estimate or a calculator.
- The values already stored for the user: `heightCm`, `weightKg`, the body measurements, and the `units` column of the account record.

**Processing.**

1. Validate the submitted choice against the supported systems; reject anything else.
2. Convert each numeric value the user submitted from the chosen system to the base units before it is validated against the stored ranges and saved: pounds to kilograms (divide by 2.20462) and inches to centimetres (multiply by 2.54). The conversion happens once, at the boundary, so no stored value is ever in two systems at the same time.
3. Convert each stored value from the base units to the chosen system when a page is rendered, and format it with the unit's label and a fixed number of decimals (one decimal for weights and lengths).
4. Apply the same formatting wherever a measurement is printed, through one shared formatting helper rather than per page, so that no page can drift from another.

**Outputs.**

- The profile page shows the chosen system as the selected option and keeps it after a reload.
- Every page that prints a measurement prints it in the chosen system with its label, for example `72.0 kg` or `158.7 lb`.
- The stored account record holds `units` and the base-unit values; it does not hold a converted copy.
- The exported file (FR-24) carries the values in the chosen system together with a unit column, so the file is readable without knowing the user's preference.

**Alternative Scenarios and Error Conditions.**

- If the submitted unit system is missing or is not one of the supported values, the system shall reject the change, keep the previously saved preference, and name the supported values.
- If a value entered in the chosen system is not a number, or converts to a value outside the accepted range for that measurement, the system shall reject the entry and name the field and the accepted range in the user's units.
- If the preference cannot be saved because the account file cannot be written, the system shall inform the user and keep the previous preference; no page shall show a mixture of the two systems.
- If a stored value cannot be read as a number, the system shall show a placeholder instead of a converted value, so that a missing number is never shown as a plausible one.
- If the user is not authenticated, the system shall redirect to the login page rather than showing or changing a preference.

**Expected Outcome.** One stored preference governs every measurement the system displays and accepts, the stored data stays in the base units, and switching the preference changes presentation only.

---

**FR-22 — Log and Review Body Measurements**

| | |
|---|---|
| **ID** | FR-22 |
| **Title** | Record body measurements over time and review the trend |
| **Priority** | **Must have** — it is the one new stored entity, and weight change is the measurement users of a fitness tracker look for first. |
| **Traces to** | UC-27 Log Body Measurement, UC-28 Review Measurement Trend; tests in `tests/test_measurements.py` |

**Description.**

The system shall allow an authenticated user to record a body measurement for a date, consisting of a weight and any of a waist, chest and hip measurement, and shall keep those records so that the user can review them later. The system shall present the recorded history newest first, and shall present a trend chart of one chosen measurement over the recorded dates, with the exact values repeated in a table underneath the chart. When more than one record exists for the same date, the most recently saved record for that date shall be the value used for that date in the chart. Each record shall be associated with the user who created it, and a user shall see and change only their own records.

**Inputs.**

- The date of the measurement, which may be today or an earlier date but not a future date.
- Any of: weight, waist, chest, hips. At least one of the four is required.
- The user's unit system (FR-21), which determines how the entered values are read and how the stored values are shown.
- The measurement to chart, chosen by the user from the measurements that have been recorded.

**Processing.**

1. Parse the date and refuse a future date.
2. Convert each entered value to the base units, then validate it against the accepted range for that measurement: weight 20 to 500 kg, waist, chest and hips 20 to 250 cm.
3. Require at least one measurement value; a record with a date and no values is not a measurement and is refused.
4. Save the record with the signed-in user's id, then return the user to the measurement page with a confirmation.
5. Build the history list for the user, newest date first, and build the trend series for the chosen measurement from the latest record per date, oldest first, so the chart runs left to right in time.
6. Draw the chart as server-rendered bars, in the same way as the progress charts of FR-14, so the feature needs no JavaScript and no network access.

**Outputs.**

- A saved measurement record belonging to the user.
- A measurement page showing: the form, the history table (date, weight, waist, chest, hips, in the chosen unit system), the trend chart for the chosen measurement, and a table of the exact values behind the chart.
- The trend chart's axis labels carry the measurement name, the unit, and the date of each point.

**Alternative Scenarios and Error Conditions.**

- If no measurement value is entered, the system shall refuse the record and ask for at least one of weight, waist, chest or hips.
- If the date is missing or is not a valid date, the system shall ask for a valid date; if it is in the future, the system shall refuse it and say so.
- If a value is not a number, is negative, or is outside the accepted range, the system shall reject the entry and name the field and its range in the user's units.
- If the user is not authenticated, the system shall redirect to the login page and save nothing.
- If the record cannot be saved because the data file cannot be written, the system shall inform the user and leave the existing records unchanged.
- If the records cannot be read, the system shall say that the history is temporarily unavailable rather than show an empty history as though the user had never recorded anything.
- If the user has recorded no measurements, or none for the chosen measurement, the system shall show an empty state that says so and shall not draw an empty chart.
- If the user asks for a measurement that has never been recorded, the system shall offer only the measurements that have values.

**Expected Outcome.** A user can record body measurements with confidence that the values were accepted, review them in order, and see how one measurement has changed over time.

---

#### G. Sharing and Data Portability

**FR-23 — Search and Filter Shared Workout Routines**

| | |
|---|---|
| **ID** | FR-23 |
| **Title** | Search and filter the published routine collection |
| **Priority** | **Should have** — the collection is usable without it while it is small, and unusable once several users publish. |
| **Traces to** | UC-21 Search Workout Library (refined); tests in `tests/test_sharing_search.py` |

**Description.**

The system shall allow an authenticated user to narrow the shared routine collection by a text search over routine titles and by the routine's creator, applied together, and shall show only the published routines that match. The search shall be case-insensitive and shall match any part of the title. Filtering shall not change which routines are eligible to appear: only routines that are currently published, and that belong to another user, shall ever appear in the collection, whether a filter is applied or not. The page shall keep the active filters visible and offer a way to clear them, and shall report how many routines matched.

**Inputs.**

- Optional search text, for example `push`.
- Optional creator, chosen from the users who currently have a published routine.
- The signed-in user's id, which excludes their own routines from the collection.

**Processing.**

1. Trim the search text; an empty or whitespace-only search is treated as no search.
2. Ask the routine repository for the published routines that belong to other users and match both filters, matching the title case-insensitively on any substring.
3. Count the matches and pass the active filters, the creator list and the count to the page.
4. Keep the filters in the query string, so the filtered view can be bookmarked and the browser's back button restores it.

**Outputs.**

- A filtered collection page showing the matching routines with their title, creator, exercise count and whether the user already has a copy.
- The active filters shown above the list, with a control to clear them.
- A result count, for example "3 routines match".

**Alternative Scenarios and Error Conditions.**

- If no published routine matches the filters, the system shall say that no routine matches, repeat the filters that were applied, and offer to clear them; it shall not show the empty state that means "nobody has published anything".
- If the collection is empty because no other user has published a routine, the system shall say so and shall not offer filters that cannot match anything.
- If a creator filter names a user who no longer has a published routine, the system shall treat the filter as matching nothing and say so.
- If the routines cannot be read, the system shall show an error message and shall not present the failure as an empty collection.
- If the search text is very long, the system shall accept it and return no matches rather than fail.
- If the user is not authenticated, the system shall redirect to the login page.

**Expected Outcome.** A user can find a routine by remembering part of its title or who wrote it, and can tell the difference between "nothing matches" and "nothing is published".

---

**FR-24 — Export Personal Records**

| | |
|---|---|
| **ID** | FR-24 |
| **Title** | Export the user's own records as one CSV file |
| **Priority** | **Should have** — it is the only way data leaves an offline application, and the requirements document of version 1.0 already promised file-based exchange. |
| **Traces to** | UC-29 Export Personal Records; tests in `tests/test_export.py` |

**Description.**

The system shall allow an authenticated user to export their own records as a single CSV file, downloaded through the browser. The file shall contain the user's workouts, meals together with their food items, goals, body measurements, and routines together with their exercises. Each row shall identify the kind of record it is, so that one table can hold records of different shapes. The file shall contain the signed-in user's records only, and shall never contain another user's records, another user's routines, or account credentials. The system shall produce the file from the records as they stand at the moment of the request, and shall not store the file or a copy of it.

**Inputs.**

- The signed-in user's id.
- The user's unit system (FR-21), which determines the units the values are written in.
- The current date, used in the file name.
- The records themselves, read from the five data files that hold them.

**Processing.**

1. Confirm the user is authenticated.
2. Read the user's records through the repositories: workouts, meals, food items for each of those meals, goals, and body measurements. Routines and their exercises are read as well, so that the file describes the user's whole record set.
3. Assemble one row per record into a common shape: a record-type column, the record's id, its date, a name, a quantity, a unit, and a detail column for the values that do not generalise. Fields that do not apply to a record type are left empty.
4. Convert measurement values to the user's unit system and write the unit into the unit column, so the file is readable without the application.
5. Build the CSV text in memory, with a header row, and only then send it.
6. Send it as a download response whose content type is `text/csv` and whose `Content-Disposition` names the file, for example `sw203-4-2026-12-17.csv`.

**Outputs.**

- One CSV file, one row per record, with a header row naming every column.
- A confirmation on the page the user came from, or the browser's own download indication.

**Alternative Scenarios and Error Conditions.**

- If the user is not authenticated, the system shall redirect to the login page and produce no file.
- If the user has no records at all, the system shall explain that there is nothing to export and shall not send an empty file that could be mistaken for a successful export of nothing.
- If any of the data files cannot be read, the system shall show an error message and shall send no file at all: a partial file would be worse than none, because the user would not know what was missing.
- If the user's records change while the export is being built, the file shall describe the state read at the start of the request; the system shall not mix two states in one file.
- If a stored value cannot be parsed, the system shall write the row with an empty cell for that value rather than fail the whole export.

**Expected Outcome.** A user can take a complete, self-describing copy of their own records out of the application in one action, and can be sure it contains nobody else's data.

---

#### H. Health Calculations

**FR-25 — Use the Health Calculators**

| | |
|---|---|
| **ID** | FR-25 |
| **Title** | Calculate BMI, BMR, TDEE and a one-repetition maximum |
| **Priority** | **Could have** — valuable to users and cheap to build once the calculators are one formula per class, but nothing else in the system depends on it. |
| **Traces to** | UC-30 Use Health Calculators; tests in `tests/test_calculators.py` |

**Description.**

The system shall provide a page on which an authenticated user can calculate four health metrics from their own figures: body mass index (BMI), basal metabolic rate (BMR), total daily energy expenditure (TDEE), and an estimated one-repetition maximum for a lift. The page shall pre-fill the inputs it can take from the user's profile — height, weight, age, sex and activity level — and shall let the user change them for the calculation without changing the stored profile. Each result shall be shown with its unit, a plain-language reading where one applies, the name of the formula used, and the disclaimer that the result is an estimate and not medical advice. The system shall not store the results.

**Inputs.**

- BMI: weight and height.
- BMR: weight, height, age and sex.
- TDEE: everything BMR needs, plus the activity level.
- One-repetition maximum: the weight lifted and the number of repetitions performed.
- Any of these may be pre-filled from the profile, and any may be overridden on the form.

**Processing.**

1. Select the formula by the calculator the user asked for.
2. Validate every input the formula needs: a number, positive, and inside a plausible range (weight 20 to 500 kg, height 50 to 250 cm, age 10 to 120 years, repetitions 1 to 30).
3. Compute: BMI as weight in kilograms divided by height in metres squared; BMR with the Mifflin-St Jeor equation; TDEE as BMR multiplied by the activity factor for the chosen activity level; the one-repetition maximum with the Epley formula, `weight x (1 + repetitions / 30)`.
4. Round the result for display, add its unit, and where a reading applies (the BMI category) state it.
5. Show the formula's name and the disclaimer with the result.

**Outputs.**

- The four results, each with its value, unit, formula name and disclaimer.
- For BMI, the category the value falls in, with the ranges stated.
- For TDEE, the activity factor that was applied.
- No stored record: the page is a calculator, not a log.

**Alternative Scenarios and Error Conditions.**

- If a required input is missing, the system shall ask for it and name the calculator that needs it.
- If an input is not a number or is outside the accepted range, the system shall reject the calculation, name the field, and show the accepted range.
- If height is zero or missing, the system shall refuse the BMI calculation rather than divide by zero.
- If the activity level is not one of the supported levels, the system shall list the supported levels.
- If the profile cannot be read, the system shall leave the fields empty and let the user type the values, rather than fill them with a guess.
- If a calculation cannot be performed for the inputs given, the system shall say so and shall not show a result.

**Expected Outcome.** A user can obtain the four common health estimates from their own figures, with the formula and the disclaimer in front of them, without the system presenting any of them as a medical measurement.

**End of Section 3.1 — Functional Requirements**

These 25 functional requirements cover the eight agreed areas of the Smart Health & Fitness Tracker at version 2.0: account and profile management, workout tracking, nutrition and calorie tracking, body measurement tracking, goal setting and progress monitoring, workout routine management and sharing, health calculators, and personal data export.

---

## 3.2 Use Case Model

### 3.2.1 Use Case Diagrams

Version 2.0 adds two use case diagrams. The first is the overall system diagram at version 2.0: every use case of the system, grouped by the actor that initiates it, with the five use cases added by FR-21 to FR-25 marked in green. The second is a domain diagram for the two new areas that change stored data, body measurements and personal data export, showing the `«include»` and `«extend»` relationships that the new requirements introduced.

![Figure 1 — Overall use case diagram at version 2.0](diagrams/fig_uc_overall.png)

**Figure 1. Overall use case diagram, version 2.0.** The Registered User actor is shown in three columns so that every association line stays short; the actor is the same actor in each column. Green use cases are new in version 2.0. Dashed grey use cases (UC-11, UC-16, UC-17, UC-25) are in the use case model but are not implemented in version 2.0.

*Note for the PDF: this figure is 19.3 inches wide at 150 dpi. Place it on a landscape page at full width, or across a fold-out page; at 6.5 inches its labels fall below 6 pt.*

Three points about this diagram are worth stating, because they are where a reader could otherwise think two use cases do the same thing:

- **UC-26 Choose Unit System refines UC-12 Convert Units.** Version 1.0 described conversion as something the System does; version 2.0 makes the choice of unit system something the user owns, and the conversion follows from it. Both remain in the model: UC-12 is the System's part, UC-26 is the user's part.
- **UC-27 Log Body Measurement and UC-28 Review Measurement Trend realise UC-08 Log Body Metrics**, which version 1.0 listed as a single use case. Logging and reviewing are separate tasks with separate preconditions and separate failures, so they are now two use cases.
- **UC-29 Export Personal Records generalises UC-24 Export Workout File.** Version 1.0 exported one routine to a file. Version 2.0 exports the user's whole record set, which subsumes the earlier case; UC-24 is kept because a future release may want routine-only export again.

![Figure 2 — Use case diagram for body measurements and personal records export](diagrams/fig_uc_domain.png)

**Figure 2. Domain use case diagram for the two new data-changing areas.** UC-27 and UC-29 both include "Authenticate the user", because both read a signed-in user's own records. UC-27 includes UC-26 and "Validate measurement values"; UC-29 includes "Collect the user's records" and is extended by the two refusal cases. The File System is a secondary actor: the export writes a file and the browser delivers it, so the export cannot be described without it.

**Reading the two diagrams together.** Figure 1 shows where the new use cases sit in the whole system and who can reach them; Figure 2 shows what happens inside the two of them that write or read stored data. UC-28, UC-30 and UC-26 have no sub-use-case structure of their own: they read what already exists and render it.

### 3.2.2 Use Case Descriptions

The table lists every use case of the system at version 2.0 and its short description. The five new use cases are marked **NEW**; the ones marked *(not in v2.0)* are in the model but are not implemented in this release, and are listed so that the model does not silently shrink.

| Use case | Short description | Status |
|---|---|---|
| UC-01 — Register | The user creates an account by entering the required details. | Implemented |
| UC-02 — Log In | The user enters their credentials to open the dashboard. | Implemented |
| UC-03 — Log Out | The user ends the current session. | Implemented |
| UC-04 — Manage Profile | The user views or updates personal information. | Implemented |
| UC-05 — Log Workout | The user records a workout and its basic details. | Implemented |
| UC-06 — Manage Workout History | The user views, edits, or deletes saved workouts. | Implemented |
| UC-07 — Estimate Calories Burned | The system estimates calories burned during a workout when enough information is available. | Implemented |
| UC-08 — Log Body Metrics | The user saves body measurements such as weight. | Realised by UC-27 and UC-28 |
| UC-09 — Log Meal | The user records a meal and its food items. | Implemented |
| UC-10 — Manage Meal History | The user reviews or edits meals and checks daily calorie intake. | Implemented |
| UC-11 — Log Daily Habits | The user records habits such as water intake and sleep. | *(not in v2.0)* |
| UC-12 — Convert Units | The system converts measurements between supported units. | Implemented (part of UC-26) |
| UC-13 — Calculate Health Metrics | The system calculates health metrics from the user's available information. | Implemented (see UC-30) |
| UC-14 — Calculate Workout Metrics | The system calculates supported workout results from entered details. | Implemented |
| UC-15 — Manage Goals | The user creates, updates, or completes personal fitness goals. | Implemented |
| UC-16 — Set Reminder | The user creates a reminder and chooses when it should appear. | *(not in v2.0)* |
| UC-17 — Send Reminder | The system displays reminders at their scheduled times. | *(not in v2.0)* |
| UC-18 — View Progress | The user views a summary of workout, meal, and goal progress. | Implemented |
| UC-19 — Manage Workout Routine | The user creates, edits, or deletes a workout routine. | Implemented |
| UC-20 — Publish Routine | The user changes whether a routine is available for sharing. | Implemented |
| UC-21 — Search Workout Library | The user searches available workout routines. | Implemented (refined by UC-28/FR-23) |
| UC-22 — Browse Shared Routines | The user views workout routines shared by others. | Implemented |
| UC-23 — Save Shared Routine | The user saves a copy of an available shared routine. | Implemented |
| UC-24 — Export Workout File | The user exports a workout routine to a file. | Implemented (see UC-29) |
| UC-25 — Import Workout File | The user imports a supported workout file into the system. | *(not in v2.0)* |
| **UC-26 — Choose Unit System** | **NEW.** The user chooses metric or imperial and every measurement is shown in it. | **Implemented (FR-21)** |
| **UC-27 — Log Body Measurement** | **NEW.** The user records weight, waist, chest and hips for a date. | **Implemented (FR-22)** |
| **UC-28 — Review Measurement Trend** | **NEW.** The user views one measurement over time as a chart and a table. | **Implemented (FR-22)** |
| **UC-29 — Export Personal Records** | **NEW.** The user downloads all of their own records as one CSV file. | **Implemented (FR-24)** |
| **UC-30 — Use Health Calculators** | **NEW.** The user calculates BMI, BMR, TDEE and a one-repetition maximum. | **Implemented (FR-25)** |

Section 3.2.3 gives the full description of each of the five new use cases. The twenty-five earlier use cases keep the descriptions they had in version 1.0.

### 3.2.3 IEEE Use Case Descriptions (UC-26 to UC-30)

Each description follows the IEEE 830 use case form: identification, actors, goal, preconditions, postconditions, trigger, the numbered main success scenario, the numbered alternate flows with the step they branch from, and the requirement and tests each flow maps to. A step is written as "actor does X; system does Y" so that the boundary between the two is visible.

---

#### UC-26 — Choose Unit System

| Field | Value |
|---|---|
| **Use case ID** | UC-26 |
| **Name** | Choose Unit System |
| **Actor(s)** | Registered User (primary); System (secondary — performs the conversions) |
| **Requirement** | FR-21 |
| **Goal** | The user states the unit system they think in, and every measurement the application shows or accepts from then on is in that system. |
| **Preconditions** | 1. The user is authenticated. 2. The account record can be read. |
| **Postconditions (success)** | The account's `units` value is the chosen system; every page renders measurements in that system; no stored measurement value has changed. |
| **Postconditions (failure)** | The previous unit system is still stored and still used; the user has been told what to correct; no partially converted value has been saved. |
| **Trigger** | The user opens the profile page and submits a different unit system. |

**Main success scenario**

1. The user opens the profile page.
2. The system reads the account record and shows the profile form, with the current unit system selected and the stored height and weight shown in that system with their units.
3. The user selects the other unit system and submits the form.
4. The system validates that the submitted value is one of the supported systems.
5. The system saves the choice on the account record.
6. The system re-renders the profile page and confirms the change, showing height and weight converted into the new system.
7. The user opens any other page that shows a measurement; the system renders every value in the new system.

**Alternate flows**

| # | Branch | Flow |
|---|---|---|
| A1 | Unsupported or missing system | At step 4 the value is empty or not a supported system. The system rejects the change, keeps the stored preference, and names the supported values. The use case ends without a change. |
| A2 | Value out of range after conversion | At step 5, a height or weight submitted in the same form converts to a value outside the accepted range. The system refuses the whole submission, names the field and the range in the user's units, and saves nothing. |
| A3 | Preference cannot be saved | At step 5 the account file cannot be written. The system reports that the preference was not saved and keeps the previous system in use; no page shows a mixture of systems. |
| A4 | Stored value unreadable | At step 2 a stored height or weight cannot be read as a number. The system shows a placeholder in that field instead of a converted number, and the rest of the form works normally. |
| A5 | Not authenticated | Before step 1 the session has expired. The system redirects to the login page and returns the user to the profile afterwards. |

**Maps to.** FR-21 (description, inputs, processing steps 1–4); tests `test_units.py` — main flow (both directions, round trip), A1, A2, A4, and the per-page regression tests that every page printing a measurement uses the shared formatter.

---

#### UC-27 — Log Body Measurement

| Field | Value |
|---|---|
| **Use case ID** | UC-27 |
| **Name** | Log Body Measurement |
| **Actor(s)** | Registered User (primary); System (secondary — validates and converts) |
| **Requirement** | FR-22 (with FR-21 included) |
| **Goal** | The user records their weight and body measurements for a date so that the change can be followed over time. |
| **Preconditions** | 1. The user is authenticated. 2. The user has a unit-system preference (FR-21) — metric is used if none is stored. |
| **Postconditions (success)** | A measurement record exists with the user's id, the date, and the values the user entered converted to the base units; the history and the trend include it. |
| **Postconditions (failure)** | No record is added; the existing history is unchanged; the user sees which field was wrong and in which units. |
| **Trigger** | The user opens the measurements page and submits the measurement form. |

**Main success scenario**

1. The user opens the measurements page.
2. The system shows the form, the history newest first, and the trend chart of the measurement last viewed (weight by default), all in the user's unit system.
3. The user enters a date, a weight, and optionally a waist, chest and hip value.
4. The system parses the date and refuses a future date.
5. The system converts each value from the user's unit system to the base units.
6. The system validates each converted value against its accepted range, and checks that at least one value was given.
7. The system saves the record with the signed-in user's id.
8. The system re-renders the page with a confirmation; the new record is first in the history and the trend chart includes it.

**Alternate flows**

| # | Branch | Flow |
|---|---|---|
| A1 | No measurement entered | At step 6 no value was given. The system refuses the record and asks for at least one of weight, waist, chest or hips. |
| A2 | Invalid or future date | At step 4 the date is missing, malformed, or in the future. The system refuses it, says which, and keeps the entered values in the form. |
| A3 | Value out of range | At step 6 a value is not a number, is negative, or lies outside its range (weight 20–500 kg, others 20–250 cm). The system names the field and its range in the user's units and saves nothing. |
| A4 | Storage failure | At step 7 the data file cannot be written. The system reports that the measurement was not saved and the existing records are unchanged. |
| A5 | History unreadable | At step 2 the records cannot be read. The system says the history is temporarily unavailable and does not show an empty history as though nothing had been recorded. |
| A6 | Not authenticated | Before step 1 the session has expired. The system redirects to the login page. |

**Maps to.** FR-22 (description, inputs, processing 1–4, outputs); FR-21 for the unit handling; tests `test_measurements.py` — main flow, A1, A2, A3, A4, A5, and the ownership test (a record written by another user never appears).

---

#### UC-28 — Review Measurement Trend

| Field | Value |
|---|---|
| **Use case ID** | UC-28 |
| **Name** | Review Measurement Trend |
| **Actor(s)** | Registered User (primary) |
| **Requirement** | FR-22 |
| **Goal** | The user sees how one body measurement has changed across the dates they recorded. |
| **Preconditions** | 1. The user is authenticated. 2. The user has at least one measurement record with the chosen measurement. |
| **Postconditions (success)** | The chart and the table show one point per recorded date, oldest first, in the user's unit system, with the exact values repeated in a table. |
| **Postconditions (failure)** | The page says why no chart is shown; no chart is drawn from partial or invented data. |
| **Trigger** | The user selects a measurement on the measurements page. |

**Main success scenario**

1. The user selects a measurement from the list of measurements they have recorded.
2. The system reads the user's records.
3. The system keeps the most recently saved record for each date.
4. The system orders those records oldest first and builds the series.
5. The system renders the chart with the measurement name, the unit and the dates on the axes.
6. The system renders the table of the exact values under the chart.

**Alternate flows**

| # | Branch | Flow |
|---|---|---|
| A1 | No records at all | At step 2 the user has no records. The system shows an empty state that says no measurements have been recorded and offers the form; no chart is drawn. |
| A2 | Measurement never recorded | At step 1 the chosen measurement has no values. The system offers only measurements that have values and says which those are. |
| A3 | Records unreadable | At step 2 the records cannot be read. The system reports that the trend is temporarily unavailable and draws nothing. |
| A4 | One point only | At step 4 only one date exists. The system draws the single point and says that a trend needs more than one measurement. |

**Maps to.** FR-22 (outputs, and the one-value-per-date rule); tests `test_measurements.py` — the trend series builder (ordering, one value per date), A1, A3, A4.

---

#### UC-29 — Export Personal Records

| Field | Value |
|---|---|
| **Use case ID** | UC-29 |
| **Name** | Export Personal Records |
| **Actor(s)** | Registered User (primary); File System (secondary — the file is written and delivered) |
| **Requirement** | FR-24 |
| **Goal** | The user obtains one CSV file holding all of their own records, to keep or open in another program. |
| **Preconditions** | 1. The user is authenticated. 2. The data files exist and can be read. |
| **Postconditions (success)** | The browser has received a CSV file containing only the user's records, with a header row; the application holds no copy of the file. |
| **Postconditions (failure)** | No file is delivered; the user has been told why; no partial file has been left on the user's machine or in the data folder. |
| **Trigger** | The user opens the export page and asks for the file. |

**Main success scenario**

1. The user opens the export page; the system shows what the export contains and how many records of each kind the user has.
2. The user asks for the file.
3. The system confirms the user is authenticated.
4. The system reads the user's workouts through the workout repository.
5. The system reads the user's meals through the meal repository, and each meal's food items through the food-item repository.
6. The system reads the user's goals through the goal repository.
7. The system reads the user's body measurements through the measurement repository.
8. The system assembles one row per record, with the record type, id, date, name, quantity, unit and detail columns, converting measurement values to the user's unit system.
9. The system builds the CSV text in memory, with a header row.
10. The system sends the text as a download response named for the user and the date.
11. The browser saves the file; the system shows the export page again with a confirmation.

**Alternate flows**

| # | Branch | Flow |
|---|---|---|
| A1 | Nothing to export | At step 3 the user has no records at all. The system explains that there is nothing to export and sends no file. |
| A2 | A data file cannot be read | At any of steps 4–7 a repository raises a read error. The system abandons the export, sends no file, and shows an error saying which part of the export failed. No partial file is produced. |
| A3 | Not authenticated | Before step 1 the session has expired. The system redirects to the login page and produces no file. |
| A4 | A stored value cannot be parsed | At step 8 one value cannot be read as a number. The system writes that cell empty and completes the rest of the export. |
| A5 | Records change during the export | Between steps 4 and 7 the user's records are changed in another tab. The file describes the state read at the start; the system does not re-read a file it has already read, so one file never mixes two states. |

**Maps to.** FR-24 (description, inputs, processing 1–6, outputs); tests `test_export.py` — main flow (one row per record, header row, content type, file name), A1, A2, A4, and the isolation test that another user's records never appear.

---

#### UC-30 — Use Health Calculators

| Field | Value |
|---|---|
| **Use case ID** | UC-30 |
| **Name** | Use Health Calculators |
| **Actor(s)** | Registered User (primary) |
| **Requirement** | FR-25 |
| **Goal** | The user calculates BMI, BMR, TDEE or a one-repetition maximum from their own figures, with the formula and the disclaimer in view. |
| **Preconditions** | 1. The user is authenticated. 2. The profile can be read, or the user is willing to type the values (see A5). |
| **Postconditions (success)** | The result is shown with its unit, the formula name and the disclaimer; nothing is stored. |
| **Postconditions (failure)** | No result is shown; the user is told which input is missing or out of range; the profile is unchanged. |
| **Trigger** | The user opens the calculators page and submits one of the four calculators. |

**Main success scenario**

1. The user opens the calculators page.
2. The system reads the profile and pre-fills height, weight, age, sex and activity level.
3. The user chooses a calculator and confirms or changes the inputs.
4. The system validates every input the chosen formula needs.
5. The system computes the result with that calculator's formula.
6. The system shows the result with its unit, the reading where one applies (the BMI category), the formula name and the disclaimer.

**Alternate flows**

| # | Branch | Flow |
|---|---|---|
| A1 | Required input missing | At step 4 a value the formula needs is empty. The system names the field and the calculator that needs it, and computes nothing. |
| A2 | Input out of range | At step 4 a value is not a number or is outside its range. The system names the field and its range and computes nothing. |
| A3 | Height is zero | At step 4 the BMI calculation would divide by zero. The system refuses it and asks for a height greater than zero. |
| A4 | Unsupported activity level | At step 4 the activity level is not one of the supported levels. The system lists the supported levels. |
| A5 | Profile unreadable | At step 2 the profile cannot be read. The system leaves the fields empty, tells the user, and lets them type the values; it does not fill them with a guess. |
| A6 | Calculation not possible | At step 5 the chosen formula cannot produce a value for the inputs given. The system says so and shows no result. |

**Maps to.** FR-25 (description, inputs, processing 1–5, outputs); tests `test_calculators.py` — one test per formula (known value in, known value out), A1, A2, A3, A4, and the disclaimer-presence test.

---

## 3.3 Traceability Matrix (FR-01 to FR-25)

Every requirement is traced to the controller that handles it, the repository or service that does the work, the model or view that presents it, and the tests that verify it. The matrix replaces the twenty-row version of Phase 4 and the per-phase tables of Phase 5; it is the single place where a reader can see that no requirement is unimplemented and no test is orphaned.

Column key: **Route** is the URL rule registered by the domain's blueprint; **Repository / service** is where the data access and the calculation live; **Model / view** is what the controller hands the data to; **Tests** is the test module that covers the requirement.

| FR | Route (blueprint.endpoint) | Repository / service | Model / view | Tests |
|---|---|---|---|---|
| FR-01 | `auth.register` — `/register` | `UserRepository.add`, `email_exists`; `services/passwords.py` (`ScryptPasswordHasher`) | `User.create`; `AuthView`, `auth/register.html` | `test_auth.py`, `test_passwords.py` |
| FR-02 | `auth.login`, `auth.logout`, `auth.dashboard` — `/login`, `/logout`, `/dashboard` | `UserRepository.find_by_email` | `User.verify_password`; `AuthView`, `auth/login.html`, `dashboard.html` | `test_auth.py` |
| FR-03 | `auth.view_profile`, `auth.update_profile` — `/profile` | `UserRepository.update` | `User.update_profile`; `AuthView`, `auth/profile.html` | `test_auth.py` |
| FR-04 | `tracker.add_workout` — `/workouts/new` | `WorkoutRepository.add` | `Workout.create`; `TrackerView`, `workouts/form.html` | `test_workouts.py` |
| FR-05 | `tracker.history` — `/workouts` | `WorkoutRepository.for_user` (newest first) | `Workout.for_user`; `TrackerView`, `workouts/history.html` | `test_workouts.py` |
| FR-06 | `tracker.edit_workout`, `tracker.delete_workout` — `/workouts/<id>/edit`, `/workouts/<id>/delete` | `WorkoutRepository.get_for_user`, `save`, `delete` | `Workout`; `TrackerView`, `workouts/confirm_delete.html` | `test_workouts.py` |
| FR-07 | `tracker.add_workout` (estimate on save) | `services/health_calculator.py` — `HealthCalculator.estimate_calories` | `Workout.calories`; calories column in `workouts/history.html` | `test_health_calculator.py`, `test_workouts.py` |
| FR-08 | `meal.add_meal` — `/meals/new` | `MealRepository.add`, `FoodItemRepository.add` | `Meal.create`, `FoodItem.create`; `MealView`, `meals/form.html` | `test_meals.py` |
| FR-09 | `meal.index`, `meal.edit_meal`, `meal.delete_meal`, `meal.delete_item` — `/meals` | `MealRepository.for_user_on`, `save`, `delete`; `FoodItemRepository.delete` | `Meal`, `FoodItem`; `MealView`, `meals/list.html`, `meals/confirm_delete.html` | `test_meals.py` |
| FR-10 | `meal.index` (daily total) | `MealRepository.for_user_on`; `services/nutrition.daily_total` | `Meal.total_and_skipped`; total line in `meals/list.html` | `test_meals.py` |
| FR-11 | `meal.set_target` — `POST /meals/target` | `UserRepository.update` | `User.update_profile` (`calorieTarget`); target strip in `meals/list.html` | `test_calorie_target.py` |
| FR-12 | `goal.create` — `/goals/new` | `GoalRepository.add` | `Goal.create`, `Goal.TYPES`; `GoalView`, `goals/form.html` | `test_goals.py` |
| FR-13 | `goal.index`, `goal.edit`, `goal.change_status` — `/goals`, `/goals/<id>/edit`, `POST /goals/<id>/status` | `GoalRepository.for_user`, `get_for_user`, `save` | `Goal.set_status`, `Goal.progress`; `GoalView`, `goals/list.html` | `test_goals.py` |
| FR-14 | `progress.index` — `/progress` | `services/progress_data.py` — `ProgressData.series`; `services/goal_progress.py` | `Goal.progress`; `ProgressView`, `progress/index.html` | `test_progress.py` |
| FR-15 | `summary.summary` — `/summary` | `WorkoutRepository.for_user`, `MealRepository.for_user_on`, `GoalRepository.active_for_user`, `UserRepository.get` | `SummaryView`, `summary.html` | `test_summary.py` |
| FR-16 | `routine.create` — `/routines/new` | `RoutineRepository.add`; `RoutineExerciseRepository.replace_for_routine` | `Routine.create`; `RoutineView`, `routines/form.html` | `test_routines.py` |
| FR-17 | `routine.edit`, `routine.delete`, `routine.detail` — `/routines/<id>` | `RoutineRepository.get_for_user`, `save`, `delete` | `Routine`; `RoutineView`, `routines/detail.html`, `routines/confirm_delete.html` | `test_routines.py` |
| FR-18 | `sharing.publish`, `sharing.unpublish` — `POST /shared/<id>/publish`, `/unpublish` | `RoutineRepository.save` | `Routine.set_published`, `is_publishable`; `SharingView`, `shared/browse.html`, `shared/detail.html` | `test_sharing.py` |
| FR-19 | `sharing.index`, `sharing.detail` — `/shared`, `/shared/<id>` | `RoutineRepository.published_by_others`, `get` | `Routine`; `SharingView`, `shared/browse.html`, `shared/detail.html` | `test_sharing.py` |
| FR-20 | `sharing.copy` — `POST /shared/<id>/copy` | `RoutineRepository.add`; `RoutineExerciseRepository.replace_for_routine` | `Routine.copy_for`, `owner_copy_exists`; `shared/detail.html` | `test_sharing.py` |
| **FR-21** | `auth.update_profile` — `/profile` | `UserRepository.update`; `services/units.py`, exposed as the `unit_weight`, `unit_height`, `unit_length`, `unit_distance` and `*_number` template filters in `views/__init__.py` | `User.units`, `height_in`, `weight_lb`; every page that prints a measurement formats through a filter | `test_units.py`; `tests/integration/test_auth_routes.py` |
| **FR-22** | `measurement.index`, `measurement.create`, `measurement.edit`, `measurement.delete` — `/measurements`, `/measurements/new`, `/measurements/<int:measurement_id>/edit`, `/measurements/<int:measurement_id>/delete` | `MeasurementRepository.for_user`, `latest_by_date`, `add`, `delete` | `Measurement`; `MeasurementView`, `measurements/index.html`, `measurements/form.html` | `test_measurements.py`; `tests/integration/test_measurement_routes.py` |
| **FR-23** | `sharing.index` with `?q=` and `?creator=` — `/shared` | `RoutineRepository.published(exclude_user_id, search, creator)` | `Routine.published_by_others`; `SharingView`, `shared/browse.html` | `test_sharing_search.py`; `tests/integration/test_sharing_routes.py` |
| **FR-24** | `export.index`, `export.download` — `/export`, `/export/download` | `services/export.py` — `RecordExport`; five repositories | `ExportView`, `export/index.html`; `Response` (CSV download) | `test_export.py`; `tests/integration/test_export_routes.py` |
| **FR-25** | `calculator.index` — `/calculators` (GET shows the form, POST calculates) | `services/calculators.py` — `FORMULAS`, four strategies: `Bmi`, `Bmr`, `Tdee`, `OneRepMax` | `CalculatorView`, `calculators/index.html` | `test_calculators.py`; `tests/integration/test_calculator_routes.py` |

**Coverage statement.** The delivered application has 39 routes across 11 blueprints (version 1 had 33 across 8). All 25 requirements have a route, an owner in the repository or service layer, and at least one automated test: 74 feature tests for FR-21 to FR-25, four for the password adapter, and 209 integration tests that drive every route through `app.test_client()`. Every route in `app.url_map` is additionally exercised by the route-inventory test in `tests/integration/test_route_inventory.py`, which fails when a route exists without a test, so a requirement cannot quietly lose its coverage when a later change adds a route. Measured coverage of `src/` is **96.61 percent** of 2715 statements, 92 missed, against the `.coveragerc` gate of 80.

---

## 3.4 Non-Functional Requirements

The five non-functional requirements of version 1.0 (NFR-01 performance, NFR-02 security, NFR-03 usability, NFR-04 reliability and data integrity, NFR-05 compatibility) are unchanged and still apply. Version 2.0 adds no new NFR; it does extend the scope of three of them, and the extensions are stated here rather than left implied:

- **NFR-02 (security) extends to the new records.** The body measurements of FR-22, the filtered shared collection of FR-23, the export of FR-24 and the profile inputs of FR-21 are all per-user data. The two-account test of NFR-02 now also attempts to read another user's measurements and to export while signed in as another user, and both attempts must be denied.
- **NFR-04 (reliability and data integrity) extends to units and to the export.** A value entered in imperial units and read back in imperial units must be the same value, and the stored metric value must not drift after repeated switches. An export must contain the same number of rows as the records it describes, and a failed export must leave no file behind.
- **NFR-03 (usability) gains one target for the new pages.** A first-time user must be able to record a body measurement and to export their records within two minutes each, without assistance, after basic instructions.

---

# 4. Appendices

## 4.1 Appendix A: Data Dictionary Additions

Version 1.0 described the intended database tables. The delivered system stores CSV files instead, as recorded in the Phase 3 and Phase 5 documents. Version 2.0 adds one file and uses one column that already existed.

**`data/measurements.csv`** — one row per recorded body measurement (FR-22).

| Column | Data type | Purpose |
|---|---|---|
| `measurementId` | int | Primary key. Unique id of the measurement record. |
| `userId` | int | Foreign key to `users.csv`. Owner of the record. |
| `date` | date (`YYYY-MM-DD`) | The day the measurement was taken. Not in the future. |
| `weightKg` | float | Body weight in kilograms. Empty when not recorded. |
| `waistCm` | float | Waist measurement in centimetres. Empty when not recorded. |
| `chestCm` | float | Chest measurement in centimetres. Empty when not recorded. |
| `hipsCm` | float | Hip measurement in centimetres. Empty when not recorded. |

**`users.csv` — column now used:** `units` (str) already existed in version 1.0 and was never read. From version 2.0 it holds the user's unit system, `metric` (the default) or `imperial`, and it is the only place the preference is stored (FR-21).

**Files read but not changed by version 2.0:** `workouts.csv`, `meals.csv`, `food_items.csv`, `goals.csv`, `routines.csv`, `routine_exercises.csv`. FR-23 adds a query over `routines.csv`, and FR-24 reads five of these files, but neither changes a column.

## 4.2 Appendix B: Glossary Additions

| Term | Meaning |
|---|---|
| Canonical unit | The unit a value is stored in regardless of the user's preference: kilograms for weight, centimetres for length. |
| Imperial | Pounds and inches. |
| Metric | Kilograms and centimetres. |
| Body measurement | One dated record of weight and any of waist, chest and hips. |
| Trend | A series of one measurement across the dates it was recorded, oldest first. |
| Export | One CSV file of the signed-in user's own records, produced on request and not stored by the system. |
| Strategy | A design pattern in which each variant of an algorithm is its own class behind a common interface. |
| Repository | The class that owns every read and write of one data file and maps its rows to entities. |
| BMI | Body mass index: weight in kilograms divided by height in metres squared. |
| BMR | Basal metabolic rate: the energy the body uses at rest, calculated here with the Mifflin-St Jeor equation. |
| TDEE | Total daily energy expenditure: BMR multiplied by an activity factor. |
| One-repetition maximum | The heaviest weight that could be lifted once, estimated here with the Epley formula. |

## 4.3 Appendix C: Change Log Against Version 1.0

| Area | Change |
|---|---|
| Requirements | 20 → 25 functional requirements. FR-21 to FR-25 added in section 3.1.2. |
| Use cases | 25 → 30. UC-26 to UC-30 added. UC-08 is realised by UC-27 and UC-28; UC-12 is refined by UC-26; UC-21 is refined by FR-23's search; UC-24 is generalised by UC-29. |
| Diagrams | Two use case diagrams added (Figures 1 and 2). |
| Traceability | The Phase 4 matrix (10 rows) and the Phase 5 tables (20 rows) are replaced by one matrix of 25 rows, tracing to repository and service as well as to controller and view. |
| Data | One new file, `measurements.csv`; the existing `units` column becomes used. |
| Scope | Body measurements, unit switching, shared-routine search, personal export and health calculators move from "not implemented" to delivered. Goal reminders, daily habits and routine import remain outside the delivered scope, and section 3.2.2 marks them as such. |

---

*End of document — SRS version 2.0.*
