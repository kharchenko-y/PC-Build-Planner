# PythonAnywhere final cutover and rollback

The 7 December 2026 public response used unversioned assets. This runbook is for the pending release candidate. Obtain the project owner's explicit approval before opening the production cutover window. The assignment also permits a verified localhost demonstration.

## Stage and verify

Upload `PC-Build-Planner-PW2-Source.zip` to the PythonAnywhere home folder. In a Bash console, use the same Python minor version as the configured Web app. Commands below show Python 3.13. Keep the console open through cutover so the paths remain available.

```bash
set -euo pipefail
umask 077
stamp=$(date -u +%Y%m%dT%H%M%SZ)
active="$HOME/apps/pc-build-planner"
stage="$HOME/apps/pc-build-planner-stage-$stamp"
old="$HOME/apps/pc-build-planner-before-$stamp"
failed="$HOME/apps/pc-build-planner-failed-$stamp"
backups="$HOME/.pcbuild-pw2/backups/$stamp"
release_venv="$HOME/.virtualenvs/pcbuild-pw2-$stamp"
mkdir -p "$stage" "$backups"
unzip -q "$HOME/PC-Build-Planner-PW2-Source.zip" -d "$stage"
python3.13 -m venv "$release_venv"
"$release_venv/bin/python" -m pip install -r "$stage/requirements-dev.txt"
cd "$stage"
"$release_venv/bin/python" -m pytest -q
```

In the **Web** tab, record the existing virtualenv and static-file mapping. The old application can be restored using the cutover paths below. Keep the existing WSGI entry point and private runtime file. They refer to the unchanged active application path and persistent database. Check the hosting expiry date and Force HTTPS.

## Back up and prepare an authentication-compatible rollback

The SQLite backup API copies a consistent snapshot, including committed changes in the write-ahead log. The commands print only integrity and row counts. They never print database contents, credentials or runtime secrets.

```bash
cp -a "$active" "$backups/application"
cp -p /var/www/yarslv_pythonanywhere_com_wsgi.py "$backups/wsgi.py"
"$release_venv/bin/python" - "$backups/database.sqlite3" <<'PY'
import json
import sqlite3
import sys
from pathlib import Path

config = Path.home() / ".pcbuild-pw2" / "runtime.json"
path = Path(json.loads(config.read_text(encoding="utf-8"))["PCBUILDER_DB"])
with sqlite3.connect(path.resolve().as_uri() + "?mode=ro", uri=True) as source:
    with sqlite3.connect(sys.argv[1]) as backup:
        source.backup(backup)
        assert backup.execute("PRAGMA quick_check").fetchall() == [("ok",)]
        assert not backup.execute("PRAGMA foreign_key_check").fetchall()
        for table in ("users", "builds", "build_items", "components"):
            print(table, backup.execute(f"SELECT count(*) FROM {table}").fetchone()[0])
PY
```

If the WSGI filename differs, use the exact path displayed on the Web tab. Keep the backup under the private hosting directory. Do not copy it into the source archive.

Run the candidate initializer against a **copy** of the backup first. It may add the already-supported `specs` column on older data. The final candidate requires no new columns or tables.

```bash
cp -p "$backups/database.sqlite3" "$backups/staging-copy.sqlite3"
"$release_venv/bin/python" - "$backups/staging-copy.sqlite3" <<'PY'
import json
import os
import sys
from pathlib import Path

runtime = Path.home() / ".pcbuild-pw2" / "runtime.json"
os.environ.update(json.loads(runtime.read_text(encoding="utf-8")))
os.environ["PCBUILDER_DB"] = sys.argv[1]
from db import connection, init_database

init_database()
with connection() as db:
    assert db.execute("PRAGMA quick_check").fetchone()[0] == "ok"
    assert not db.execute("PRAGMA foreign_key_check").fetchall()
    print("Candidate initialized the staging copy.")
PY
```

## Cut over and reload

Plan a short window when the site is idle. After approval, set the Web tab virtualenv to the release virtualenv shown by `printf '%s\n' "$release_venv"`. Keep the active directory name. If the copied database needed an initializer, run `"$release_venv/bin/python" deploy/bootstrap.py` from the staged folder before swapping directories. It uses the existing runtime file and preserves the hosted accounts. A failed initialization is a stop condition.

```bash
cd "$HOME"
mv -- "$active" "$old"
if ! mv -- "$stage" "$active"; then
    mv -- "$old" "$active"
    exit 1
fi
```

Click **Reload** in the PythonAnywhere Web tab. On a previously used browser, load the public page and check that CSS and JavaScript URLs now include `?v=` followed by twelve hexadecimal characters. Verify through browser Network, or from the Bash console:

```bash
curl -fsS https://yarslv.pythonanywhere.com/ | grep -E '/static/(styles\.css|actions\.js)\?v=[0-9a-f]{12}'
curl -fsS https://yarslv.pythonanywhere.com/register | grep -F 'Create a student account'
curl -sS -o /dev/null -w '%{http_code}\n' https://yarslv.pythonanywhere.com/report
```

Expect 401 for the anonymous report. Sign in with an existing classroom student account and open its original build. Separately use a disposable build to verify creation, the €375 total, a CPU mismatch, search, report, CSV, modification, confirmed deletion and logout. Verify an existing admin account can reach catalogue maintenance and a student cannot. Reload and verify the original build again. Check Web error/server logs and browser console/network. Keep passwords out of recordings and issue comments.

## Roll back with the live database intact

A successful login with the candidate can upgrade an old hash to Argon2id. The pre-candidate application needs the candidate's `db.py` password verifier and the candidate virtualenv to read those hashes. Keep both even if reverting the interface. The live SQLite file, accounts, builds and private configuration stay in place.

```bash
cd "$HOME"
cp -p "$active/db.py" "$old/db.py"
mv -- "$active" "$failed"
if ! mv -- "$old" "$active"; then
    mv -- "$failed" "$active"
    exit 1
fi
```

Leave the Web tab on the release virtualenv, reload and verify home, classroom login, saved builds and reports. The older code does not expose self-registration, but accounts created since cutover can log in. Retain the pre-cutover backups for investigation. Any database recovery requires a separate decision about newer writes and approval before restoring data.
