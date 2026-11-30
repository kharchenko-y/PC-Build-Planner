# Checkpoint 4 — Integrated application

## Demonstration (2–5 minutes)

Use a disposable build, not the existing classroom example. Sign in with the provisioned student account. Do not display passwords.

| Time | Show | Expected evidence |
|---|---|---|
| 0:00–0:45 | Create an €800 build, add Ryzen 5 7600, MSI PRO B650M-A WIFI and the €55 DDR5 kit | €375 total, €425 remaining; both supported checks pass |
| 0:45–1:30 | Choose CPU, search LGA1700 within CPU category, replace with Core i5-14400F, then restore Ryzen | Search uses related category data; mismatch names sockets; restore matching parts |
| 1:30–2:10 | Edit budget; open report, print preview and CSV; show Cards/List | Updated values, itemized report, persistent view preference |
| 2:10–2:45 | Narrow viewport to mobile width | Slots, navigation and summary remain usable |
| 2:45–3:45 | Show security tests and restricted catalogue management | Student denied admin access; invalid CSRF and other-owner requests rejected |
| 3:45–4:15 | Explain admin CSV import, then remove disposable build with confirmation | Admin-only data maintenance; explicit deletion confirmation |

## Security evidence

| Control | Implementation | Automated evidence |
|---|---|---|
| Parameter binding | catalogue.py lookup; app.py database queries | test_search_sql_injection_is_data |
| Output escaping | Jinja templates, app.py page | test_build_update_delete_and_xss_escaping |
| CSRF | app.py check_token | test_csrf_blocks_write; test_view_cookie_requires_csrf_and_survives_logout |
| Ownership and roles | app.py owned_build, require_admin | test_unauthorized_own_build; test_role_blocks_admin_only; test_other_owner_cannot_export_build |
| Session expiration and logout | app.py user_from_request, revoke_login | test_expired_session_is_rejected; test_logout_revokes_previously_issued_session |
| Upload validation | catalogue.py csv_rows, app.py import_components | test_import_rejects_invalid_file_without_changes; test_csv_input_validation; test_csv_transaction_rolls_back_on_conflict |
| Password hashes | db.py make_password_hash, verify_password | test_password_hash_is_salted_and_verifiable |
| Server validation and confirmation | domain.py money_cents, app.py require_confirmation | test_reject_invalid_budget; test_delete_requires_explicit_confirmation |

## Verification status

30 November: the combined cache and security changes passed 34 tests and 12 subtests on FastAPI 0.128.2 / Starlette 0.50.0 / pytest 9.0.2. Run `python -m pytest -q` from the checked-out branch to reproduce. The run used an extracted builder release, with application and static-file blob hashes checked against GitHub and both PRs' test changes applied. The 24 November PythonAnywhere staging run covered the earlier 30-test suite. New tests have not been run on the host. Existing responsive screenshots are in docs/screenshots. Repeat the live authenticated walkthrough before presenting.

Account provisioning requires lecturer approval. Compatibility only checks CPU socket and memory type. Final browser, validation, accessibility and release evidence remains for Checkpoint 5. Confirm make-up checkpoint arrangements with lecturer; do not record marks as awarded without confirmation.

These notes and additional tests were prepared with ChatGPT assistance for team review. Both students should reproduce the demonstration and explain their actual contributions.
