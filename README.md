# PC Build Planner

A Vilnius University Practical Work II application for planning desktop PCs part by part. A build has seven slots (processor, motherboard, memory, graphics card, storage, power supply, case) filled from a catalogue of real components. The planner keeps the total against a budget and checks CPU socket and memory type against the motherboard. Catalogue prices are demonstration values.

**Team:** Yaroslav Kharchenko and Yurii Bat, 2026. Yaroslav coordinated development, reviewed changes, managed GitHub and deployed the classroom site with substantial AI assistance. Yurii presented the intermediate checkpoints. Confirmed and pending individual contributions are recorded in [the contribution log](docs/05_backlog.md). [Contact the team](mailto:yaroslav.kharchenko@knf.stud.vu.lt).

![Build editor with seven part slots and the summary panel](docs/screenshots/builder.png)

## Run locally

Use Python 3.11 or newer. From the extracted project directory in PowerShell:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
.\.venv\Scripts\python.exe setup_db.py
.\.venv\Scripts\python.exe -m pytest -q
.\.venv\Scripts\python.exe -m uvicorn app:app --host 127.0.0.1 --port 8000
```

On Windows, use `py -m venv .venv` if your Python installation uses the launcher. On macOS or Linux, use `python3 -m venv .venv` and replace `.\.venv\Scripts\python.exe` with `.venv/bin/python` in the remaining commands. Running `setup_db.py` again upgrades an older local database without losing builds.

Open http://127.0.0.1:8000. Choose **Create a student account**, or use the local seed accounts `student` and `admin` with password `demo12345`. The uppercase/lowercase spelling of an existing username is significant. In production, the bootstrap command creates separate classroom accounts with random passwords. Production initialization rejects local demo passwords on the reserved local accounts.

## Features

- **Builder.** Each build shows seven slots in assembly order. An empty slot explains what to pick and opens the catalogue filtered to that slot. Filled slots show key specifications, price, Change and Remove. The next empty slot is highlighted.
- **Choosing parts.** In build context the catalogue shows whether each part fits the parts already chosen and what the total becomes. A filled slot offers Replace, which swaps the part in one step. Storage can hold several drives; memory kits and drives have quantities.
- **Budget and checks.** A summary panel shows total, budget, remaining or over amount, progress and both checks with the names of the parts involved. It does not check power supply wattage, cooling, BIOS or case fit, and says so.
- **Catalogue.** 27 real parts with key specifications. Search matches model, socket, memory type and specifications, and filters by category. Search uses Fetch when JavaScript is available; the plain form works without it.
- **Reports.** A printable parts sheet per build with every slot, quantities, prices and check results. CSV export lists the same items.
- **Administration.** Administrators add, edit, delete and import parts (CSV with an optional `specs` column). A part used in a build cannot be deleted.
- **Preferences.** A 30-day `pcbuild_view` cookie stores the Cards or List view of My builds.

Totals are calculated from current catalogue prices in integer cents. See [builder redesign notes](docs/08_builder_redesign.md) for the reasoning behind the interface.

## Architecture and security

| File | Responsibility |
|---|---|
| `app.py` | FastAPI routes, server-rendered views, validation and access checks |
| `config.py` | Runtime environment rules |
| `db.py`, `database/schema.sql` and `database/seed_components.csv` | SQLite connections, password hashes, schema, catalogue seed and its in-place upgrade |
| `domain.py` and `catalogue.py` | Money, slot and compatibility rules, part fit hints, search and CSV import |
| `templates/` and `static/` | English HTML, CSS, part drawings and browser interactions |
| `tests/` | Python/SQLite checks and HTTP integration tests |

SQL statements bind input values. Jinja escapes HTML text. Forms use CSRF tokens, logout invalidates the server-side session, and production cookies are Secure, HttpOnly and SameSite=Lax. Server-side login records expire after two hours. Build access is scoped to the owner, and catalogue writes require the admin role. Self-registration always creates a student, and Argon2id protects new password hashes. Existing PBKDF2 hashes upgrade on the next successful login. Account recovery and account management are outside the classroom scope.

## Deployment

Follow [the PythonAnywhere guide](deploy/README.md) for free HTTPS hosting using `a2wsgi` and persistent SQLite. Running `deploy/bootstrap.py` again after an update adds the `specs` column and replaces the placeholder parts with the real models in place, so saved builds keep their items. Keep credentials, runtime configuration and the database outside static directories and source control. The web app must run in production mode on the host.

The [classroom deployment](https://yarslv.pythonanywhere.com/) was updated on 7 December 2026 to the application from merge commit `0c2ad49` (PR #4). PythonAnywhere Python 3.13 staging passed 39 tests and 12 subtests, with existing data preserved on a private database copy. The public home, login and new registration pages were confirmed after reload; an anonymous report request returned 401. The candidate uses content-hashed static URLs; their live response hashes, authenticated production workflows and host logs still require verification. See the [deployment and rollback runbook](deploy/FINAL_RELEASE.md) and [Checkpoint 5 evidence](docs/checkpoints/09_testing_and_release.md).

## Test commands and materials

- `python -m pytest -q` runs all tests with development dependencies installed.
- `python -m unittest discover -s tests -p test_domain.py -v` runs Python/SQLite tests without external test dependencies.
- [Requirements](docs/01_requirements.md), [design](docs/02_design.md), [ER diagram](docs/er_diagram.mmd), [backend evidence](docs/checkpoints/04_backend_evidence.md), [integrated application demo](docs/checkpoints/07_integrated_application.md), [Checkpoint 5 demo](docs/checkpoints/09_demo_script.md), [final verification record](docs/checkpoints/09_testing_and_release.md), and [video storyboard](docs/checkpoints/10_video_storyboard.md).

## Dependencies and attribution

Python 3.11+, SQLite from Python, FastAPI, Uvicorn, Jinja2, python-multipart, itsdangerous, a2wsgi and pwdlib with Argon2. Development dependencies are pytest, HTTPX and Beautiful Soup. Supported ranges are in the requirements files. See [the final verification record](docs/checkpoints/09_testing_and_release.md) for tested versions. The HTML, CSS, part drawings, icons and diagrams are project materials. Part names and specifications in the seed catalogue come from manufacturer data, and prices are invented for the demonstration. The interface font is Fira Sans by The Mozilla Foundation and Telefonica S.A., under the SIL Open Font License 1.1. A Latin subset and its licence are in `static/fonts/`. No resources load from other sites.

Material AI assistance was used for the initial prototype, code changes and documentation. ChatGPT helped prepare checkpoint explanations and integration tests. Claude contributed to the [interface redesign](docs/07_interface_redesign.md) and [builder redesign](docs/08_builder_redesign.md). Codex helped review and implement the release changes, prepare and run tests, and produce and revise the documentation, report, presentation and demonstration materials. The revised video uses Microsoft neural English narration. Both students must review, reproduce and be able to explain each submitted feature. See the [contribution log](docs/05_backlog.md) for evidence and fields that require student confirmation.
