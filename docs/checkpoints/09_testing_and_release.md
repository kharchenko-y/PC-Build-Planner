# Checkpoint 5 testing and release

The 7 December 2026 checks started from GitHub main at `8805e76881e0a7dda575fc3d8bb8769f202350e6`. The candidate branch is `release/pw2-final`.

The [four-minute demonstration script](09_demo_script.md) and [video storyboard](10_video_storyboard.md) use the same local dataset.

## Reproduced results

| Check | Expected | Actual |
|---|---|---|
| Unchanged base | Reproduce the historical test claim against the checked-out app | 34 tests and 12 subtests passed |
| Candidate suite | Complete HTTP and SQLite suite using disposable databases | 39 tests and 12 subtests passed |
| Registration and authentication | Register and log in as a student. Reject invalid, reserved and duplicate names and an attempted role change. Preserve the existing account and build when a legacy hash is upgraded | Passed in the HTTP suite. Both browsers completed registration and login |
| User permissions | Reject wrong token, other-owner requests and student catalogue writes. Expired and revoked sessions lose access | Passed in the HTTP suite |
| Build and component workflows | Create, read, update and explicitly confirm deletion. Preserve referenced catalogue data | Passed in the HTTP/SQLite suite. Both browsers completed student build CRUD |
| Search, calculation and reports | Join category and text filters. Demonstrate €375 from three parts and €425 remaining. Show a socket mismatch for the Intel CPU on an AM5 board | Passed in both engines. Downloaded CSV contained the expected model and total |
| CSV and database integrity | Reject invalid or oversized input. Roll back an import if any row conflicts. Cascade when deleting an owned build and restrict referenced parts | Passed in the HTTP/SQLite suite |
| Preference and assets | Cards/List persists through logout. CSS and JS URLs carry a current content hash | Passed in the HTTP suite. The browser check confirmed the List cookie |
| Browser console and network | No page errors, unexpected HTTP failures or failed requests on the completed normal workflow | Passed in Chromium 159.0.8154.6 and Firefox 159.0 after allowing each navigation and its assets to settle |
| Responsive checks | Build, catalogue and report fit the sampled viewport | Passed at 1366, 768, 640 and 390 CSS pixels in both engines |
| Sample accessibility | Keyboard-visible skip-link focus, landmark target, labelled registration fields, associated invalid-login feedback and usable report fallback | Passed in both engines. Chromium at actual 200% tab zoom reduced the available width from 1264 to 632 CSS pixels without document overflow. Five sampled text pairs ranged from 5.13:1 to 16.03:1 |
| JavaScript-disabled workflow | Login, category-and-query search as a full GET and browser Print instructions remain available | Passed in both engines |
| Markup and styles | No validation errors for six representative rendered HTML responses and the project stylesheet | Nu Html Checker 26.11.28 reported zero HTML and CSS errors. CSSTree Validator 4.0.1 separately flagged the standards-defined print `@page` margin descriptor. Nu and Chromium print output accepted it |

Automated environment was Windows with Python 3.12.14, SQLite 3.53.1, FastAPI 0.165.2, Starlette 1.10.0, pytest 9.2.0, HTTPX 0.29.0 and Playwright 1.65.3. Starlette issued one deprecation warning about its HTTPX integration. The test results include validation of transaction semantics and the legacy database upgrade.

Run `python -m pytest -q`. For optional browser reproduction, install Playwright separately with `python -m pip install playwright==1.65.3`, run `python -m playwright install chromium firefox`, and start the application from the README using a disposable database. Run `python tests/browser_check.py --base http://127.0.0.1:8000 --output browser-evidence`. The browser script creates disposable users and builds. Run Nu with `java -jar vnu.jar --stdout --format text` followed by the six captured HTML files (home, register, builder, search, mismatch and report), and use `java -jar vnu.jar --css --stdout --format text static/styles.css`.

The `@page` margin descriptor is documented in [MDN's CSS at-rule reference](https://developer.mozilla.org/en-US/docs/Web/CSS/Reference/At-rules/@page#page_properties). The Chromium print PDF showed the report with its print styles.

## Defects corrected

| Observed issue | Change and verification |
|---|---|
| Fetch updated the results but left category links and counts tied to the previous query | Refresh the results and navigation from the same server response. The two browser checks inspect the active category link after a search |
| Quick budget form included a stale title | Save through a budget-only endpoint. An HTTP regression test submits an older title and confirms the current title remains |
| Print button had no action with scripts disabled | Provide browser Print instructions by default and enable the button when the script loads. Verified in both engines |
| A generic landing-page div had a prohibited accessible name | Give the part preview a group role. Nu passes the resulting HTML |
| An unexpected server error used the default response | Return a generic error page. A simulated internal failure produced HTTP 500 without the internal message |
| Operator workflow had no confirmed lecturer approval | Add student self-registration while retaining existing accounts. Use Argon2id for new hashes and upgrade older hashes on successful login |

## Screenshots and release status

- [Builder with €375 total](evidence/builder.png)
- [Homepage captured in a fresh tab without active keyboard focus](evidence/home-clean.png)
- [Asynchronous category and text search](evidence/search.png)
- [Named CPU socket mismatch](evidence/mismatch.png)
- [Mobile layout at 390 CSS pixels](evidence/mobile.png)
- [Chromium at 200% zoom](evidence/zoom-200.png)
- [Printable parts report](evidence/report.png)

Before cutover, the public PythonAnywhere landing page on 7 December returned HTTP 200 and referenced unversioned CSS and JavaScript. Later that day the operator checked the approved archive SHA-256, installed dependencies in a separate Python 3.13 virtualenv, and ran pip check and the suite on PythonAnywhere: 39 tests and 12 subtests passed (one Starlette TestClient deprecation warning). Backups were created. On a private copy of the actual hosted SQLite database, staging preserved 2 users, 3 builds and 13 build items; integrity, PBKDF2-to-Argon2id compatibility, access restrictions and compatible rollback passed. The script reported STAGING PASS and LIVE INITIALIZER NEEDED: no. PR #4 was merged at `0c2ad490a79059061e281aa5582817f66b65a54e`, with the same tree as the approved candidate. The operator replaced the application directory, selected the new virtualenv and reloaded the app. A browser screenshot confirmed the new homepage and registration link. A separate public retrieval confirmed home, login and registration pages and an anonymous report HTTP 401. Live asset hashes, existing-account login, authenticated hosted workflows and host logs were not independently verified after cutover. The [cutover and rollback runbook](../../deploy/FINAL_RELEASE.md) preserves the live database. The assignment accepts a working localhost setup.

The revisions to the report, slides and video use the same application implementation. The updated [site map](visuals/site-map.svg), [ER diagram](visuals/er-diagram.svg) and [request flow](visuals/request-flow.svg) match the release routes and describe session and ownership reads before protected writes. The revised video records the browser print layout, the actual CSV download, a student write restriction and the report restriction after logout. See the [revised storyboard](10_video_storyboard.md).

The team reports that arrangements for two missed updates were discussed with the lecturer. Record the exact assessment outcome and topic/stack decisions when confirmed. The classroom release lacks application-level login and registration rate limiting and automated account recovery. Compatibility remains limited to processor socket and memory type.
