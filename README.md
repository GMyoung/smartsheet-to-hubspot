# Smartsheet to HubSpot

A picture dictionary for staff moving from the two Smartsheet logs (Patient Intake (MAIN) and NM Patient Log) to HubSpot.
Live at https://gmyoung.github.io/smartsheet-to-hubspot/

- The page looks like the old sheet. Click the column you used to fill; the bar at the bottom says what it was and has the button **Walk me through it in HubSpot**.
- The walkthrough starts on the ICT Patients list, goes into the patient, to the right tab and to the field, one step at a time, with the place circled on a screenshot.
- A second mode, **How do I...**, is not tied to a Smartsheet column: pick a task (add an insurance, verify a policy, log a call, ...) and get a few steps, each one screenshot with one circle and one short sentence. Switch between the two modes with the two buttons at the top of the page.

Links: `#hph/J` and `#nm/F` open one Smartsheet column (sheet / column letter); `#task` lists the tasks; `#task/<slug>` opens one task straight away, for example `#task/verify-insurance`. The slugs are the `slug` values of `TASKS` in `build.py`.

Every patient, phone number and address here is made up; the screenshots are from the test sandbox.

## Keeping it current

This site is kept current with HubSpot: every change staff can see (a field, card, tab, button, step or name) is carried into the staff handbook and into this site in the same piece of work (HubSpot project, decision D225).

What to change, by what changed in HubSpot:

| What changed | Change here |
|---|---|
| How a task is done (a button, a label, the order of the steps) | The task in `TASKS` in `build.py`: each step is `(screen, [x, y, w, h], sentence, kind[, extra help])`. Use the exact names on the screen. `python -I build.py` stops if a screen or a circle is outside the picture |
| How a thing is done, or its name | The text: `GROUPS` in `scripts/smartsheet_dictionary.py` of the HubSpot project (columns: Smartsheet column, sheet letters, what it was, where it is now, how it is done now) |
| A field moved on its card, or a card looks different | Retake that card's screenshot (table below), then fix the circles in `TARGETS` in `build.py` |
| A tab was renamed or moved, or a form opens from another button | `TAB_STEP`, `TAB_OF` and `BEFORE` in `build.py`, with a new screenshot if the tab row or menu looks different |
| A new field that takes over an old column | A row in `GROUPS`, a circle in `TARGETS` |
| The Smartsheet side (a column, the fake rows) | `sheets.json` |

Then:

1. After a text change, run `python -I scripts/smartsheet_dictionary.py` in the HubSpot project first (it rewrites the text table there and stops if a column of either sheet is missing or used twice). Then here `python -I build.py`: it reads `GROUPS` from `E:\CodeX\hubspot-ict-cm\scripts\smartsheet_dictionary.py`, writes `data.js`, and stops if a circle names a dictionary row or a screenshot that does not exist.
2. Look at the changed column in a browser. Serve the folder (`python -I -m http.server 8765 --bind 127.0.0.1`) and open `http://127.0.0.1:8765/#hph/J` (sheet / column letter); a file opened straight from disk does not load in the test browser.
3. Commit and push; GitHub Pages publishes `main` in about a minute.

### The two sheets

`sheets.json` holds the header and the made-up rows of both logs. The NM sheet is the user's own template (`NM_Patient_Log_TEMPLATE_5_sample_patients.xlsx`, 2026-11-19): the same 73 headers in the same order, its five sample patients (555 phone numbers, example.com addresses), one colour per column (`fills`) and its column widths (`widths`). A sheet with `fills` is coloured by column; a sheet without (Humboldt Park) is coloured by row from the tick columns (`ROW_RULES` in `build.py`). To take over a new template, convert it the same way and keep every column letter covered in `smartsheet_dictionary.py`.

### Screenshots

All are 1568 x 726 (`build.py` stops on any other size, and on a picture in `img/` that is not listed in `SCREENS`), taken in the sandbox (portal 52133122) on the demo patient Brenda Castellanos, a made-up person (the first fake row of the Humboldt Park sheet). Circles are `[x, y, width, height]` in pixels of the screenshot. Never use a screenshot from production or of a real patient.

| File in `img/` | Shows | Retake when this changes (HubSpot project) |
|---|---|---|
| `new-patient` | New ICT Patient page | `coverage-card/src/app/pages/Home.tsx` |
| `patients-list` | ICT Patients list | the list's columns or the left menu |
| `left-card` | The left card, About This ICT Patient (retaken 2026-12-29 without Hospital Team Owner) | the left card's fields |
| `overview-1`, `-2`, `-3`, `-4`, `overview-casetype`, `overview-callback`, `-notclosed`, `-closed`, `whats-left` | Patient page: tab row, Next Step, Case box, Last Contact with Callback Time, Not closed yet, the closed case with Undo Confirmation, Letters, team boxes, Liens and Care, Medical Follow-up; the Case Type list; the What's Left panel | `OverviewCard.tsx`, the left sidebar, the tab row |
| `tabs-more`, `activities-menu` | The More tabs menu, the Add activities menu | the tab row, HubSpot's own menus |
| `demographics-1`, `-2`, `-3` | Patient Demographics tab | `DemographicsCard.tsx`, `dob.tsx`, `address.tsx` |
| `ed-notes`, `ed-notes-hpi`, `ed-visit` | Hospital EMR tab: ED Visit (its notes come first), the HPI Notes tab, the Visit card | `EdVisitCard.tsx`, `CaseNotesCard.tsx` |
| `tracker-1`, `-3`, `-close`, `ed-other-visits` | Hospital EMR tab: H1 to H3 and the Step 2 box, the closed case, Close the hospital account?, Other ER / Hospital Visits (retaken 2026-12-29) | `HospitalTrackerCard.tsx` |
| `log-call`, `log-call-outcome` | Log a Call and its Call outcome list | HubSpot's call form, the call outcomes |
| `insurance-top`, `-coverage-type`, `-form`, `-form-save`, `-policy`, `-second`, `-added`, `-moved`, `-verify`, `-verify-result`, `-verify-failed`, `-notpl`, `-notpl-form`, `-notpl-reason` | Insurance and Verification tab: Case Documents, the New Insurance form, the Payer Order (two policies), Verify, Added to Hospital EMR, Step 1: Close the Case (the last four retaken 2026-12-29 on an administrator's screen) | `CoverageCard.tsx` |
| `attorney-top`, `-status`, `-form`, `-current`, `-referred`, `-rejected`, `-rejected-edit` (rejected ones retaken 2026-12-29), `-verify`, `-verify-method`, `-verify-result` | Patient Attorney tab | `AttorneyCard.tsx` |
| `lien-top`, `lien-form` | Lien and Collection tab, New Lien | the Lien and Collection card |

The demo patient has two policies on purpose (Allstate first, Progressive second, made up) so the Payer Order list shows Move Up and Move Down. Keep Allstate first.

Not on the site yet: the Care Coordination record (no screenshots), so columns that live there have text only. The Lien and Collection tab shows only the empty list and the New Lien form (no lien is made in the sandbox).

## Files

- `index.html`: the page (the sheet, the bottom bar, the walkthrough). No build step, no libraries.
- `build.py`: writes `data.js` from `sheets.json` (the fake rows), the dictionary text of the HubSpot project and the `TASKS`.
- `sheets.json`, `img/`, `data.js` (generated; committed so GitHub Pages can serve it).
