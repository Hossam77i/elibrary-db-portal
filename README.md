# E-Library Database Portal

- A role-based **Flask + PyMySQL + MariaDB** web portal for the normalized **E-Library (3NF)** database covering **116 tables** (post-migration, **2,322 rows**, **155 foreign keys**), **9 reporting views (`v_*`)**, and **22 synonym alias views (`syn_*`)**.

## Features
- **SQL-Based Authentication** using `USER.Email` and `USER.Password_Hash` (`SHA2(..., 256)`)
- **Role-Based Access Control (RBAC)** enforced both in the UI and server-side (`ADMIN`, `SECURITY`, `STAFF`, `USER`)
- **54 Pre-built Report Buttons** grouped by category — each item has **two buttons**:
  - `▶ <Report Name>` executes the SQL live on MariaDB and renders a report
  - `SQL` displays that report's exact SQL in the pinned **bottom-right SQL viewer** *(hidden until clicked)*
- **Quick Updates (10 Transactional `UPDATE` Actions)** using `syn_*` alias views and live BEFORE / AFTER `v_*` view comparisons
- **Quick Deletes (6 Simple Leaf-Table `DELETE` Actions)** inside transactions with confirmation prompts and BEFORE / AFTER row counts
- **Printable Reports & CSV Export**
- **Role-Filtered Table Browser** (masks `Password_Hash` automatically)
- Full documentation in [REPORT.md](REPORT.md), [REQUIREMENTS.md](REQUIREMENTS.md), and the 3 generated PDF reports

## Views & Synonyms (`db/updates.sql`)
- **Reporting Views (9):** `v_invoice_balance`, `v_invoice_discount`, `v_subscription_days_left`, `v_seats_available`, `v_plan_prices`, `v_session_length`, `v_resource_rating`, `v_takedown_age`, `v_incident_summary`
- **Synonym Alias Views (22):** `syn_invoice`, `syn_payment`, `syn_promo_code`, `syn_redeems`, `syn_subscription`, `syn_subscription_plan`, `syn_plan_type`, `syn_seat_assignment`, `syn_reading_session`, `syn_review`, `syn_moderation_action`, `syn_resource`, `syn_takedown_request`, `syn_incident`, `syn_incident_vulnerability`, `syn_vulnerability`, `syn_user`, `syn_bookmark`, `syn_favorite`, `syn_notification`, `syn_search_query`, `syn_resource_tag`

## Files
| File | Description |
|---|---|
| `app.py` | Flask backend, SQL login, RBAC enforcement, 54 preset queries, CSV export |
| `templates/login.html` | Sign-in page with demo account autofill and login SQL preview |
| `templates/index.html` | Main dashboard with dual-button sidebar and bottom-right SQL dock |
| `elibrary_sql.txt` | Full SQL script (`CREATE TABLE IF NOT EXISTS` for R1–R115 + 2,300 `INSERT`s) |
| `elibrary.db` | SQLite copy of the exact same 115-table, 2,300-row database |
| `REPORT.md` | Complete report documenting all 54 buttons, RBAC access, and exact SQL queries |
| `start.sh` | One-command startup script for MariaDB + Flask |
| `requirements.txt` | Python dependencies (`Flask`, `PyMySQL`) |

## Quick Start (After Reboot)
```bash
pip install -r requirements.txt
./start.sh
```
Open **`http://127.0.0.1:5000`** in your browser.

> **First-time MariaDB setup:** Load `elibrary_sql.txt` into a MariaDB database named `elibrary` and create user `'elibrary'@'127.0.0.1'` (or set `ELIB_DB_HOST`, `ELIB_DB_PORT`, `ELIB_DB_USER`, `ELIB_DB_PASS`, `ELIB_DB_NAME` environment variables).

## Demo Accounts (Local Lab)
| Tier | Role | Email | Password |
|---|---|---|---|
| **ADMIN** | System Admin | `user19@elibrary.example` | `AdminPassword123!` |
| **SECURITY** | Security Analyst | `user17@elibrary.example` | `SecurityPassword123!` |
| **STAFF** | Librarian | `user5@elibrary.example` | `StaffPassword123!` |
| **USER** | Reader | `user1@elibrary.example` | `ReaderPassword123!` |
| **Blocked** | Guest (`Suspended`) | `user20@elibrary.example` | `UserPassword123!` |

*(Before running on a fresh database, hash demo passwords with `UPDATE USER SET Password_Hash = SHA2('<password>', 256) WHERE User_ID = <id>;` and ensure `user19` has `Account_Status = 'Active'`.)*
