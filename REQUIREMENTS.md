# E-Library Database Portal — Business & System Requirements Specification (BSRS)

**Project:** E-Library Management, Reporting & Security Portal  
**Database:** `elibrary` (MariaDB `11.8.6`, 115 tables in 3NF, 154 foreign keys, 2,300 sample rows)  
**Application Stack:** Python `3.13`, Flask, PyMySQL, HTML/CSS/JS  
**Repository:** `https://github.com/Hossam77i/elibrary-db-portal`  
**Version:** `1.0`  
**Date:** `2026-12-22`

---

## 1. Purpose & Scope

### 1.1 Purpose
This document defines the **business requirements**, **stakeholders and their requirements**, **functional requirements**, **non-functional requirements**, **business rules**, and **system constraints** for the **E-Library Database Portal**.

### 1.2 Scope
The system provides:
- A fully normalized **3NF relational database** (**115 relations, R1–R115**) covering library catalog management, digital files and chapters, reader engagement, loans/holds/requests, institutional memberships, subscriptions/billing/refunds, licensing/takedowns, digital preservation, and cybersecurity incident tracking.
- A **role-based web reporting portal** (`http://127.0.0.1:5000`) authenticated against MariaDB (`USER.Email` + `SHA-256` `Password_Hash`).
- **54 pre-built analytical and operational reports** using dual-button controls (**`▶ Run`** to execute live SQL and **`SQL`** to inspect the query on demand in the bottom-right viewer).
- **Printable report views**, **CSV exports**, and a **role-filtered table browser** covering all 115 tables.

### 1.3 Out of Scope
- Online payment gateway integration (payments/refunds are tracked in the database only).
- Public internet deployment / TLS certificate provisioning (current deployment targets localhost `127.0.0.1`).
- Arbitrary raw SQL execution from the web UI (restricted to whitelisted server-side queries and table names to prevent SQL injection).
- External email/SMS delivery infrastructure (notification preferences and logs are stored in the DB).

---

## 2. Business Objectives & Requirements

| ID | Business Objective | Business Requirement | Success Metric / Verification |
|---|---|---|---|
| **BR-01** | Centralized, normalized library data | Consolidate all catalog, user, billing, preservation, licensing, and security records into one 3NF schema with zero redundant transitive/partial dependencies. | 115 tables (R1–R115), 154 FKs, 0 integrity/FK violations. |
| **BR-02** | Role-appropriate data access & privacy | Prevent normal readers from viewing other users' PII, billing records, takedown disputes, or security incidents. | Server-side RBAC returns `403` for unauthorized endpoints and tables across all 4 tiers. |
| **BR-03** | Self-service reader visibility | Allow readers, students, faculty, and researchers to view their own profile, loans, holds, downloads, bookmarks, notifications, and subscriptions. | 7 user-scoped `My Account` reports filtered by `WHERE User_ID = %s`. |
| **BR-04** | Operational reporting for staff | Give librarians and domain staff live aggregated reports on circulation, catalog coverage, revenue, refunds, licenses, and preservation. | 44 reports available to `STAFF`; 54 reports available to `ADMIN`. |
| **BR-05** | Security & compliance oversight | Enable security analysts and compliance officers to track open incidents, unpatched High/Critical CVEs, analyst workload, and open takedowns. | Dedicated `SECURITY` tier with 30 reports and 96 accessible tables. |
| **BR-06** | Auditability & academic transparency | Allow users/evaluators to inspect the exact SQL behind every report and export results for documentation. | On-demand `SQL` button per report (bottom-right viewer), Print Report, and CSV export. |
| **BR-07** | Reliability & easy local recovery | Maintain reproducible schema/data scripts and fast local restart after system reboot. | `elibrary_sql.txt`, `elibrary.db`, `elibrary_backup_v2/`, and `start.sh`. |

---

## 3. Stakeholders & Their Requirements

### 3.1 Stakeholder Register

| Stakeholder Group | Mapped DB Roles (`ROLE`) | Access Tier | Primary Interest |
|---|---|---|---|
| **System & Institution Administrators** | `System Admin`, `Institution Admin`, `Senior Librarian` | `ADMIN` | Full visibility, user/role governance, billing audits, backups, and complete table access. |
| **Security & Compliance Team** | `Security Analyst`, `Compliance Officer` | `SECURITY` | Monitoring security incidents, unpatched High/Critical CVEs, evidence/workload, and copyright takedowns. |
| **Library Operations & Domain Staff** | `Librarian`, `Archivist`, `Cataloger`, `Editor`, `Moderator`, `Curator`, `Acquisitions`, `Licensing`, `Billing`, `Support` | `STAFF` | Managing catalog metadata, loans, holds, requests, subscriptions, licenses, refunds, and digital preservation. |
| **End Users / Patrons** | `Reader`, `Student`, `Faculty`, `Researcher`, `Guest` | `USER` | Discovering resources, checking ratings/downloads/categories, and tracking personal account activity. |
| **Rights Holders & Claimants** | External (`RIGHTS_HOLDER`, `CLAIMANT` tables) | *No direct portal login* | Proper license coverage, concurrent loan compliance, and timely copyright takedown resolution. |
| **Academic Reviewers / Developers** | Project team / evaluators | *Uses portal + SQL/repo* | Clear 3NF mapping, readable multi-JOIN SQL queries, reproducible setup, and complete documentation. |

### 3.2 Stakeholder Requirements

#### A. System & Institution Administrators (`ADMIN`)
- **SR-ADM-01:** Authenticate securely with `Email` and `Password_Hash` (blocked if `Account_Status != 'Active'`).
- **SR-ADM-02:** Access all **54 / 54** report buttons, including user-level billing (`Subscriptions by User`, `Invoices by User`, `Payments by User`, `Users with Most Refunds`) and IAM reports (`Active Users & Roles`, `Role Permissions`, `Notifications by User`).
- **SR-ADM-03:** Browse any of the **115 / 115** database tables (with `Password_Hash` masked in the UI).
- **SR-ADM-04:** Print reports and export report datasets to CSV.
- **SR-ADM-05:** Maintain backups (`elibrary_backup`, `elibrary_backup_v2`) and restart MariaDB + Flask via `start.sh`.

#### B. Security & Compliance Team (`SECURITY`)
- **SR-SEC-01:** View **Open Incidents by Severity** with estimated financial impact, linked CVEs, and assigned analysts.
- **SR-SEC-02:** Identify **Unpatched High/Critical CVEs** with CVSS rating bands and affected devices (`DEVICE_VULNERABILITY`).
- **SR-SEC-03:** Track **Analyst Workload (Hours)** including investigation counts and evidence items collected.
- **SR-SEC-04:** Review **Open Takedown Requests**, preservation copies by region, and storage usage by format.
- **SR-SEC-05:** Be restricted from billing tables and `USER` / `ROLE` / `PERMISSION` admin records (`403` enforced server-side).

#### C. Library Operations & Domain Staff (`STAFF`)
- **SR-STF-01:** Monitor **Active Loans (Not Returned)**, **Top 15 Users by Loans**, **Resources with Most Loans**, **Holds by User**, and **Pending Resource Requests**.
- **SR-STF-02:** Track reader engagement metrics (`Downloads`, `Reading Sessions`, `Bookmarks`, `Annotations`, `Search Queries`, `Reading Goals`, `Achievements` by user).
- **SR-STF-03:** View aggregated business reports (`Revenue by Payment Method`, `Subscription Plan Revenue`, `Refund Summary by Status`, `License with Most Users`, `License Agreements Summary`).
- **SR-STF-04:** Oversee digital preservation (`Preservation Copies by Region`, `Storage Usage by File Format`) and `Open Takedown Requests`.
- **SR-STF-05:** Browse operational tables (**100 / 115**), while blocked from security incident tables and sensitive user/role credential tables.

#### D. End Users / Patrons (`USER`)
- **SR-USR-01:** Access only their own personal records (`My Profile & Role`, `My Loans`, `My Holds`, `My Downloads`, `My Bookmarks`, `My Notifications`, `My Subscriptions & Invoices`), strictly scoped by their authenticated `User_ID`.
- **SR-USR-02:** Discover resources via public catalog and engagement reports (`Top Resources with Most Authors`, `Authors List`, `Resources, Publishers & Categories`, `Available Resources After 2015`, `Resource Count per Category`, `Languages`, `Chapters`, `Series`, `Publishers`, `Highest-Rated`, `Most Downloaded`, `Most Favorited`, `Public Reading Lists`, `Institutions by Country`, `Plans with Highest Promo Discount`).
- **SR-USR-03:** Have zero access to other users' PII, financial aggregates, security incidents, takedown disputes, or the raw table browser (`403` enforced).

#### E. Rights Holders & Claimants (Indirect Stakeholders)
- **SR-RGT-01:** Ensure every loan links to a valid `LICENSE_AGREEMENT` (`Max_Concurrent_Loans`, `Agreement_Status`).
- **SR-RGT-02:** Track resource ownership (`HELD_BY`), agreement coverage (`COVERS`), and takedown requests (`TAKEDOWN_REQUEST`, `RAISES_TAKEDOWN`, `DECIDES_TAKEDOWN`) referencing a normalized `CLAIMANT`.

#### F. Academic Reviewers / Evaluators / Developers
- **SR-DEV-01:** Inspect the exact SQL query behind every report button on demand (`SQL` button → bottom-right panel, hidden by default).
- **SR-DEV-02:** Verify 1NF/2NF/3NF normalization and exact mapping of all 62 ERD entities (57 regular + 5 weak) and 100 relationships into 115 relations.
- **SR-DEV-03:** Re-run the database and portal cleanly from GitHub (`README.md`, `REPORT.md`, `elibrary_sql.txt`, `requirements.txt`, `start.sh`).

---

## 4. Functional Requirements (FR)

### 4.1 Authentication & Session Management
- **FR-01:** Unauthenticated requests to `/` redirect to `/login` (`302`); unauthenticated requests to `/api/*` return `401`.
- **FR-02:** `POST /api/login` validates `email` and `password` using parameterized MariaDB SQL checking `u.Email = %s AND u.Password_Hash = SHA2(%s, 256)`.
- **FR-03:** Accounts where `Account_Status != 'Active'` are rejected with `403`.
- **FR-04:** Invalid credentials return `401` with a generic error message (no user enumeration).
- **FR-05:** `POST /api/logout` clears the server session and redirects to `/login`.
- **FR-06:** Session cookies enforce `HttpOnly` and `SameSite=Lax`.

### 4.2 Role-Based Access Control (RBAC)
- **FR-07:** Every database `ROLE.Role_Name` maps to one of 4 tiers: `ADMIN`, `SECURITY`, `STAFF`, or `USER`.
- **FR-08:** `GET /api/meta` returns only the report buttons and table names authorized for the logged-in user's tier.
- **FR-09:** `GET /api/query/<id>`, `GET /api/query/<id>/csv`, and `GET /api/table/<name>` re-check tier authorization server-side and return `403` if denied.

### 4.3 Reporting & Dual-Button UI
- **FR-10:** The sidebar displays authorized reports grouped by category with a live text filter box.
- **FR-11:** Each report item provides **two side-by-side buttons**:
  1. **`▶ <Report Name>`** — executes the SQL on MariaDB and renders the report card (category, title, description, generated-by user/role, timestamp, row count, data table).
  2. **`SQL`** — toggles the **bottom-right SQL viewer** showing that report's exact formatted SQL query.
- **FR-12:** The bottom-right SQL viewer stays **hidden by default** on both `/login` and `/` until explicitly clicked, and provides **`Copy`**, **`Minimize/Expand`**, and **`Close`** controls.
- **FR-13:** Each executed report supports **Print Report** (print stylesheet includes inline SQL and hides navigation/dock) and **Export CSV** download.
- **FR-14:** User-scoped reports (`My Account`) substitute the authenticated user's `User_ID` via parameterized SQL (`%s`), never trusting a client-supplied user ID.

### 4.4 Table Browser
- **FR-15:** Non-`USER` roles can select an authorized table from a dropdown and click **`View Report`** to inspect up to 50 rows (capped server-side at 200).
- **FR-16:** Requested table names are validated strictly against a whitelist queried from `information_schema.tables` for schema `elibrary`.
- **FR-17:** `Password_Hash` column values are always masked (`•••••••• (SHA-256 hidden)`) in table browser output.

### 4.5 Database Structure & Data Integrity
- **FR-18:** The database enforces all **115 relations (R1–R115)** in **3NF**, including 5 weak entities (`RESOURCE_FILE`, `METADATA_FIELD`, `CHAPTER`, `DEPARTMENT`, `DEVICE_VULNERABILITY`), 3 unary self-referencing FKs, 3 1:1 `UNIQUE` FKs (`FIXITY_CHECK.Event_ID`, `RESULTS_IN.Resource_ID`, `ANALYST.User_ID`), and composite FKs to `RESOURCE_FILE`, `METADATA_FIELD`, and `DEPARTMENT`.
- **FR-19:** Derived attributes (e.g., `Status`, `Times_Used`, `Is_Read`, `Session_Length`, `Item_Count`, `Average_Rating`, `Download_Count`, `Invoice_Status`, `Check_Result`) are computed dynamically in SQL rather than stored.

---

## 5. Non-Functional Requirements (NFR)

| ID | Category | Requirement |
|---|---|---|
| **NFR-01** | **Security** | All SQL queries accepting input use parameterized placeholders (`%s`). Dynamic table names are whitelisted via `information_schema.tables`. No arbitrary SQL endpoint exists. |
| **NFR-02** | **Security** | Passwords are stored as `SHA-256` hashes in MariaDB (recommended production upgrade: `bcrypt`/`argon2` via `werkzeug.security`), never plaintext. Session cookies use `HttpOnly` + `SameSite=Lax`. |
| **NFR-03** | **Network Isolation** | MariaDB (`127.0.0.1:3306`), Flask (`127.0.0.1:5000`), and optional Adminer (`127.0.0.1:8088`) bind strictly to loopback. |
| **NFR-04** | **Performance** | Preset queries return within interactive latency (< 1s locally on 2,300 rows) using indexed primary/foreign keys and `LIMIT` caps. |
| **NFR-05** | **Usability** | Clean responsive UI with no external CDN dependency (works fully offline), clear role accent badges, instant sidebar search filter, and printable CSS layout. |
| **NFR-06** | **Maintainability** | Single-file backend (`app.py`), clean HTML templates (`login.html`, `index.html`), declarative `QUERIES` registry, reproducible SQL script (`elibrary_sql.txt`), and automated live verification. |
| **NFR-07** | **Portability** | Standard SQL schema runs verbatim on both **MariaDB 11.8.6** and **SQLite 3** (`elibrary.db`), with environment variable overrides (`ELIB_DB_*`). |
| **NFR-08** | **Data Accuracy** | Multi-table joins use `COUNT(DISTINCT ...)` and `GROUP_CONCAT(DISTINCT ...)` to prevent duplicate-row count inflation. |
| **NFR-09** | **Recoverability** | Full clean backups stored in `elibrary_backup/` and `elibrary_backup_v2/` (including `mariadb-dump`), plus one-command startup via `start.sh`. |

---

## 6. Key Business Rules

1. **BRule-01 (Account Status):** Only users with `Account_Status = 'Active'` may sign in to the portal.
2. **BRule-02 (Least Privilege):** Users default to the `USER` tier unless their assigned `ROLE.Role_Name` explicitly maps to `STAFF`, `SECURITY`, or `ADMIN`.
3. **BRule-03 (Data Ownership):** Personal `My Account` queries always filter by the session's `User_ID`.
4. **BRule-04 (Normalization — 3NF):** Every city maps to one country (`CITY`); every claimant email maps to one claimant (`CLAIMANT`); every plan type maps to one `Max_Seats` (`PLAN_TYPE`); every license type maps to one set of terms (`LICENSE_TYPE`); every CVSS score maps to one severity band (`CVSS_RATING`).
5. **BRule-05 (1:1 Cardinality):** Each `FIXITY_CHECK` links to a unique `PRESERVATION_EVENT`; each `RESULTS_IN` links a submission to a unique `RESOURCE`; each `ANALYST` links to a unique `USER`.
6. **BRule-06 (Credential Privacy):** Raw `Password_Hash` values are never rendered in the table browser or report responses.

---

## 7. System Architecture & Constraints

```
Browser (Brave / Chrome)
        │  HTTP (127.0.0.1:5000)
        ▼
Flask Web Application (app.py)
  ├─ Session Auth (Email + SHA2(..., 256))
  ├─ RBAC Layer (ADMIN / SECURITY / STAFF / USER)
  ├─ 54 Whitelisted Report Queries + CSV/Print
  └─ Whitelisted Table Browser (Password_Hash masked)
        │  PyMySQL (127.0.0.1:3306)
        ▼
MariaDB 11.8.6 (`elibrary` — 115 tables, 154 FKs, 2,300 rows)
```

### Technical Constraints
- Runs locally without `sudo` using a user-space MariaDB instance (`mariadb-data/`, `mariadb-run/`).
- Production deployment would require switching from Flask's dev server to a WSGI server (`gunicorn`), HTTPS, CSRF protection on state-changing routes, and `argon2`/`bcrypt` password hashing.
- Current seed data populates 20 rows per table (1:1 ID alignment for demo clarity); multi-row aggregation queries remain accurate on larger datasets via `COUNT(DISTINCT ...)` and `GROUP_CONCAT(DISTINCT ...)`.

---

## 8. Traceability Matrix (Summary)

| Requirement Group | Implemented By | Status |
|---|---|---|
| **BR-01, FR-18, FR-19** (3NF Database) | `elibrary_sql.txt`, `elibrary.db`, MariaDB `elibrary` | Verified (`115` tables, `154` FKs, `2,300` rows) |
| **BR-02, FR-01–FR-09** (Auth & RBAC) | `app.py` (`/login`, `/api/login`, `ROLE_TIERS`, `login_required`), `login.html` | Verified (`401`/`403` guards tested for all 4 tiers) |
| **BR-03, FR-14** (User Self-Service) | 7 `My Account` queries (`WHERE User_ID = %s`) | Verified (`User_ID = 1` scoping tested) |
| **BR-04, BR-05, FR-10–FR-13** (54 Reports & UI) | `app.py` (`QUERIES`), `index.html` (dual buttons + click-only bottom-right SQL dock + CSV/Print) | Verified (`54/54` queries passing live on MariaDB) |
| **FR-15–FR-17** (Table Browser) | `app.py` (`/api/table/<name>`), `index.html` | Verified (whitelist + `Password_Hash` masking) |
| **BR-06, BR-07, NFR-09** (Docs & Recovery) | `REPORT.md`, `README.md`, `start.sh`, `elibrary_backup/`, `elibrary_backup_v2/` | Verified |
