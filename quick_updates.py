"""Quick Updates blueprint — 10 transactional UPDATE actions using syn_* & v_* views."""

from datetime import date, datetime
from decimal import Decimal

import pymysql
from flask import Blueprint, jsonify, request, session

quick_bp = Blueprint("quick_updates", __name__)

ACTIONS_META = [
    {
        "id": "mark-invoice-paid",
        "num": 1,
        "title": "Mark Invoice as PAID",
        "view": "v_invoice_balance",
        "synonyms": ["syn_payment", "syn_invoice"],
        "roles": ["STAFF", "ADMIN"],
        "description": "Marks pending payment(s) for an invoice as Paid using syn_payment.",
        "fields": [
            {"name": "invoice_id", "label": "Invoice", "type": "select", "source": "unpaid_invoices"},
        ],
    },
    {
        "id": "apply-promo-invoice",
        "num": 2,
        "title": "Apply Promo Code to Invoice",
        "view": "v_invoice_discount",
        "synonyms": ["syn_invoice", "syn_redeems", "syn_promo_code"],
        "roles": ["STAFF", "ADMIN"],
        "description": "Applies a promo code discount to an invoice total and links it in syn_redeems (derived Times_Used updates automatically).",
        "fields": [
            {"name": "invoice_id", "label": "Invoice", "type": "select", "source": "all_invoices"},
            {"name": "promo_id", "label": "Promo Code", "type": "select", "source": "promos"},
        ],
    },
    {
        "id": "renew-subscription",
        "num": 3,
        "title": "Renew Subscription",
        "view": "v_subscription_days_left",
        "synonyms": ["syn_subscription", "syn_subscription_plan"],
        "roles": ["STAFF", "ADMIN"],
        "description": "Moves End_Date forward by the plan's Duration_Days and clears Cancelled_At.",
        "fields": [
            {"name": "subscription_id", "label": "Subscription", "type": "select", "source": "subscriptions"},
        ],
    },
    {
        "id": "cancel-subscription",
        "num": 4,
        "title": "Cancel Subscription & Release Seats",
        "view": "v_seats_available",
        "synonyms": ["syn_subscription", "syn_seat_assignment"],
        "roles": ["STAFF", "ADMIN"],
        "description": "Sets Cancelled_At = NOW(), Auto_Renew = 0, and releases all active seats (Released_At = NOW()).",
        "fields": [
            {"name": "subscription_id", "label": "Active Subscription", "type": "select", "source": "active_subscriptions"},
        ],
    },
    {
        "id": "reassign-seat",
        "num": 5,
        "title": "Reassign Seat to Another User",
        "view": "v_seats_available",
        "synonyms": ["syn_seat_assignment", "syn_user"],
        "roles": ["STAFF", "ADMIN"],
        "description": "Reassigns an active seat assignment to another user after checking seat availability.",
        "fields": [
            {"name": "seat_assignment_id", "label": "Active Seat", "type": "select", "source": "active_seats"},
            {"name": "user_id", "label": "New User", "type": "select", "source": "users"},
        ],
    },
    {
        "id": "adjust-plan-prices",
        "num": 6,
        "title": "Raise / Lower Plan Prices (%)",
        "view": "v_plan_prices",
        "synonyms": ["syn_subscription_plan"],
        "roles": ["ADMIN"],
        "description": "Adjusts subscription plan prices by a percentage (all plans or one Plan_Type).",
        "fields": [
            {"name": "percent", "label": "Percent Change (e.g. 10 or -5)", "type": "number", "step": "0.5", "default": "10"},
            {"name": "plan_type", "label": "Plan Type (blank = all)", "type": "select", "source": "plan_types", "optional": True},
        ],
    },
    {
        "id": "close-reading-session",
        "num": 7,
        "title": "Close Reading Session",
        "view": "v_session_length",
        "synonyms": ["syn_reading_session"],
        "roles": ["USER", "STAFF", "ADMIN"],
        "description": "Sets End_Time on a reading session and calculates Session_Length_Minutes.",
        "fields": [
            {"name": "session_id", "label": "Reading Session", "type": "select", "source": "sessions"},
            {"name": "end_time", "label": "End Time (YYYY-MM-DD HH:MM:SS)", "type": "text", "default": ""},
        ],
    },
    {
        "id": "moderate-review",
        "num": 8,
        "title": "Approve or Reject Review",
        "view": "v_resource_rating",
        "synonyms": ["syn_moderation_action", "syn_review"],
        "roles": ["STAFF", "ADMIN"],
        "description": "Updates review moderation status (Approve / Reject) and recalculates approved average rating.",
        "fields": [
            {"name": "review_id", "label": "Review", "type": "select", "source": "reviews"},
            {"name": "action_type", "label": "Decision", "type": "select_static", "options": ["Approve", "Reject", "Flag"]},
            {"name": "reason", "label": "Reason / Note", "type": "text", "default": "Updated via Quick Updates"},
        ],
    },
    {
        "id": "resolve-takedown",
        "num": 9,
        "title": "Resolve Takedown Request",
        "view": "v_takedown_age",
        "synonyms": ["syn_takedown_request"],
        "roles": ["SECURITY", "ADMIN"],
        "description": "Marks an open takedown request Resolved, sets Decided_At = NOW(), and computes Days_Open.",
        "fields": [
            {"name": "takedown_id", "label": "Open Takedown Request", "type": "select", "source": "open_takedowns"},
        ],
    },
    {
        "id": "close-incident",
        "num": 10,
        "title": "Close Security Incident",
        "view": "v_incident_summary",
        "synonyms": ["syn_incident", "syn_incident_vulnerability", "syn_vulnerability"],
        "roles": ["SECURITY", "ADMIN"],
        "description": "Closes an open security incident, sets Resolved_At = NOW(), and shows highest linked CVSS score.",
        "fields": [
            {"name": "incident_id", "label": "Open Incident", "type": "select", "source": "open_incidents"},
        ],
    },
]

ACTION_MAP = {a["id"]: a for a in ACTIONS_META}


def _ser(v):
    if isinstance(v, Decimal):
        return float(v)
    if isinstance(v, datetime):
        return v.strftime("%Y-%m-%d %H:%M:%S")
    if isinstance(v, date):
        return v.isoformat()
    if isinstance(v, bytes):
        return v.decode("utf-8", errors="replace")
    return v


def _clean(rows):
    return [{k: _ser(v) for k, v in r.items()} for r in rows]


def _get_conn():
    from app import DB_CONFIG
    return pymysql.connect(**DB_CONFIG, autocommit=False)


def _fetch_all(cur, sql, params=None):
    if params:
        cur.execute(sql, params)
    else:
        cur.execute(sql)
    return _clean(cur.fetchall())


@quick_bp.route("/api/quick-updates/meta")
def quick_meta():
    u = session.get("user")
    if not u:
        return jsonify({"error": "Authentication required"}), 401
    tier = u["tier"]
    allowed = [a for a in ACTIONS_META if tier in a["roles"]]

    with _get_conn() as conn:
        with conn.cursor() as cur:
            unpaid = _fetch_all(cur, """
                SELECT Invoice_ID AS id,
                       CONCAT('#', Invoice_ID, ' ', Invoice_Number, ' — Balance ', Remaining_Balance, ' ', Currency) AS label
                FROM v_invoice_balance WHERE Invoice_Status = 'UNPAID' ORDER BY Invoice_ID;""")
            all_inv = _fetch_all(cur, """
                SELECT Invoice_ID AS id,
                       CONCAT('#', Invoice_ID, ' ', Invoice_Number, ' — ', Current_Total, ' ', Currency) AS label
                FROM v_invoice_discount ORDER BY Invoice_ID;""")
            promos = _fetch_all(cur, """
                SELECT Promo_ID AS id,
                       CONCAT(Code, ' (', Discount_Percent, '% off)') AS label
                FROM syn_promo_code ORDER BY Promo_ID;""")
            subs = _fetch_all(cur, """
                SELECT Subscription_ID AS id,
                       CONCAT('#', Subscription_ID, ' ', Plan_Name, ' — Ends ', End_Date, ' (', Derived_Status, ')') AS label
                FROM v_subscription_days_left ORDER BY Subscription_ID;""")
            active_subs = _fetch_all(cur, """
                SELECT Subscription_ID AS id,
                       CONCAT('#', Subscription_ID, ' ', Plan_Name, ' — ', Active_Seats, '/', Max_Seats, ' seats') AS label
                FROM v_seats_available WHERE Cancelled_At IS NULL ORDER BY Subscription_ID;""")
            active_seats = _fetch_all(cur, """
                SELECT sa.Seat_Assignment_ID AS id,
                       CONCAT('Seat #', sa.Seat_Assignment_ID, ' (Sub #', sa.Subscription_ID, ' — User ', sa.User_ID, ')') AS label
                FROM syn_seat_assignment sa WHERE sa.Released_At IS NULL ORDER BY sa.Seat_Assignment_ID;""")
            users = _fetch_all(cur, """
                SELECT User_ID AS id, CONCAT('#', User_ID, ' ', First_Name, ' ', Last_Name, ' (', Email, ')') AS label
                FROM syn_user ORDER BY User_ID;""")
            ptypes = _fetch_all(cur, "SELECT Plan_Type AS id, CONCAT(Plan_Type, ' (Max ', Max_Seats, ')') AS label FROM syn_plan_type ORDER BY Plan_Type;")

            if tier == "USER":
                sessions = _fetch_all(cur, """
                    SELECT Session_ID AS id,
                           CONCAT('#', Session_ID, ' ', Title, ' (', COALESCE(Session_Length_Minutes, 0), ' min)') AS label
                    FROM v_session_length WHERE User_ID = %s ORDER BY Session_ID;""", (u["user_id"],))
            else:
                sessions = _fetch_all(cur, """
                    SELECT Session_ID AS id,
                           CONCAT('#', Session_ID, ' ', User_Name, ' — ', Title, ' (', COALESCE(Session_Length_Minutes, 0), ' min)') AS label
                    FROM v_session_length ORDER BY Session_ID;""")

            reviews = _fetch_all(cur, """
                SELECT rv.Review_ID AS id,
                       CONCAT('Review #', rv.Review_ID, ' on ', r.Title, ' (★', rv.Rating, ', ', COALESCE(ma.Action_Type, 'None'), ')') AS label
                FROM syn_review rv
                JOIN syn_resource r ON rv.Resource_ID = r.Resource_ID
                LEFT JOIN syn_moderation_action ma ON rv.Review_ID = ma.Review_ID
                ORDER BY rv.Review_ID;""")
            takedowns = _fetch_all(cur, """
                SELECT Takedown_ID AS id,
                       CONCAT('#', Takedown_ID, ' ', Title, ' — ', Days_Open, ' days open') AS label
                FROM v_takedown_age WHERE Request_Status = 'Open' ORDER BY Takedown_ID;""")
            incidents = _fetch_all(cur, """
                SELECT Incident_ID AS id,
                       CONCAT(Incident_Code, ' — ', Title, ' (', Severity, ', CVSS ', Highest_CVSS_Score, ')') AS label
                FROM v_incident_summary WHERE Status = 'Open' ORDER BY Incident_ID;""")

    return jsonify({
        "actions": allowed,
        "options": {
            "unpaid_invoices": unpaid,
            "all_invoices": all_inv,
            "promos": promos,
            "subscriptions": subs,
            "active_subscriptions": active_subs,
            "active_seats": active_seats,
            "users": users,
            "plan_types": ptypes,
            "sessions": sessions,
            "reviews": reviews,
            "open_takedowns": takedowns,
            "open_incidents": incidents,
        },
        "views": [
            "v_invoice_balance", "v_invoice_discount", "v_subscription_days_left",
            "v_seats_available", "v_plan_prices", "v_session_length",
            "v_resource_rating", "v_takedown_age", "v_incident_summary",
        ],
    })


@quick_bp.route("/api/quick-updates/<action_id>", methods=["POST"])
def run_quick_update(action_id):
    u = session.get("user")
    if not u:
        return jsonify({"error": "Authentication required"}), 401
    action = ACTION_MAP.get(action_id)
    if not action:
        return jsonify({"error": "Unknown Quick Update action."}), 404
    if u["tier"] not in action["roles"]:
        return jsonify({"error": f"Access denied for role {u['role_name']} ({u['tier']})."}), 403

    data = request.get_json(silent=True) or {}
    dry_run = bool(data.get("dry_run", False))

    conn = _get_conn()
    try:
        conn.begin()
        with conn.cursor() as cur:
            before_rows = []
            after_rows = []
            rows_changed = 0
            calc = ""
            sql_text = ""

            if action_id == "mark-invoice-paid":
                inv_id = int(data["invoice_id"])
                before_rows = _fetch_all(cur, "SELECT * FROM v_invoice_balance WHERE Invoice_ID = %s;", (inv_id,))
                if not before_rows:
                    raise ValueError(f"Invoice #{inv_id} not found.")
                sql_text = """UPDATE syn_payment p
JOIN syn_invoice i ON p.Invoice_ID = i.Invoice_ID
SET p.Payment_Status = 'Paid', p.Amount = i.Total_Amount, p.Attempted_At = NOW()
WHERE p.Invoice_ID = %s AND p.Payment_Status <> 'Paid';"""
                cur.execute(sql_text, (inv_id,))
                rows_changed = cur.rowcount
                if rows_changed == 0:
                    raise ValueError("0 rows changed — invoice is already paid or has no pending payment row.")
                after_rows = _fetch_all(cur, "SELECT * FROM v_invoice_balance WHERE Invoice_ID = %s;", (inv_id,))
                b, a = before_rows[0], after_rows[0]
                paid_diff = float(a["Amount_Paid"]) - float(b["Amount_Paid"])
                calc = f"Balance {b['Remaining_Balance']:.2f} - Payment {paid_diff:.2f} = {a['Remaining_Balance']:.2f}, status {a['Invoice_Status']}"

            elif action_id == "apply-promo-invoice":
                inv_id = int(data["invoice_id"])
                promo_id = int(data["promo_id"])
                before_rows = _fetch_all(cur, "SELECT * FROM v_invoice_discount WHERE Invoice_ID = %s;", (inv_id,))
                if not before_rows:
                    raise ValueError(f"Invoice #{inv_id} not found.")
                promo = _fetch_all(cur, "SELECT Promo_ID, Code, Discount_Percent FROM syn_promo_code WHERE Promo_ID = %s;", (promo_id,))
                if not promo:
                    raise ValueError("Promo code not found.")
                pct = float(promo[0]["Discount_Percent"])
                code = promo[0]["Code"]
                sub_id = before_rows[0]["Subscription_ID"]
                old_total = float(before_rows[0]["Current_Total"])
                disc_amt = round(old_total * pct / 100.0, 2)
                sql_text = """UPDATE syn_invoice
SET Total_Amount = ROUND(Total_Amount - (Total_Amount * %s / 100), 2)
WHERE Invoice_ID = %s;
-- Also links promo in syn_redeems so derived Times_Used updates:
UPDATE syn_redeems SET Promo_ID = %s WHERE Subscription_ID = %s;"""
                cur.execute(
                    "UPDATE syn_invoice SET Total_Amount = ROUND(Total_Amount - (Total_Amount * %s / 100), 2) WHERE Invoice_ID = %s;",
                    (pct, inv_id),
                )
                rows_changed += cur.rowcount
                cur.execute(
                    "UPDATE syn_redeems SET Promo_ID = %s WHERE Subscription_ID = %s;",
                    (promo_id, sub_id),
                )
                rows_changed += cur.rowcount
                if rows_changed == 0:
                    raise ValueError("0 rows changed.")
                after_rows = _fetch_all(cur, "SELECT * FROM v_invoice_discount WHERE Invoice_ID = %s;", (inv_id,))
                a = after_rows[0]
                calc = f"Total {old_total:.2f} - Discount ({code} {pct:.2f}%) {disc_amt:.2f} = {a['Current_Total']:.2f}; derived Times_Used = {a['Times_Used']}"

            elif action_id == "renew-subscription":
                sub_id = int(data["subscription_id"])
                before_rows = _fetch_all(cur, "SELECT * FROM v_subscription_days_left WHERE Subscription_ID = %s;", (sub_id,))
                if not before_rows:
                    raise ValueError("Subscription not found.")
                sql_text = """UPDATE syn_subscription s
JOIN syn_subscription_plan sp ON s.Plan_ID = sp.Plan_ID
SET s.End_Date = DATE_ADD(s.End_Date, INTERVAL sp.Duration_Days DAY),
    s.Cancelled_At = NULL
WHERE s.Subscription_ID = %s;"""
                cur.execute(sql_text, (sub_id,))
                rows_changed = cur.rowcount
                if rows_changed == 0:
                    raise ValueError("0 rows changed.")
                after_rows = _fetch_all(cur, "SELECT * FROM v_subscription_days_left WHERE Subscription_ID = %s;", (sub_id,))
                b, a = before_rows[0], after_rows[0]
                calc = f"Days left {b['Days_Left']} + {b['Duration_Days']} days = {a['Days_Left']} days (End_Date {b['End_Date']} → {a['End_Date']})"

            elif action_id == "cancel-subscription":
                sub_id = int(data["subscription_id"])
                before_rows = _fetch_all(cur, "SELECT * FROM v_seats_available WHERE Subscription_ID = %s;", (sub_id,))
                if not before_rows:
                    raise ValueError("Subscription not found.")
                sql_text = """UPDATE syn_subscription
SET Cancelled_At = NOW(), Auto_Renew = 0
WHERE Subscription_ID = %s AND Cancelled_At IS NULL;
UPDATE syn_seat_assignment
SET Released_At = NOW()
WHERE Subscription_ID = %s AND Released_At IS NULL;"""
                cur.execute("UPDATE syn_subscription SET Cancelled_At = NOW(), Auto_Renew = 0 WHERE Subscription_ID = %s AND Cancelled_At IS NULL;", (sub_id,))
                c1 = cur.rowcount
                cur.execute("UPDATE syn_seat_assignment SET Released_At = NOW() WHERE Subscription_ID = %s AND Released_At IS NULL;", (sub_id,))
                c2 = cur.rowcount
                rows_changed = c1 + c2
                if c1 == 0:
                    raise ValueError("0 rows changed — subscription is already cancelled.")
                after_rows = _fetch_all(cur, "SELECT * FROM v_seats_available WHERE Subscription_ID = %s;", (sub_id,))
                b, a = before_rows[0], after_rows[0]
                calc = f"Cancelled subscription #{sub_id}; released {c2} active seat(s). Active seats {b['Active_Seats']} → {a['Active_Seats']}, Available {b['Available_Seats']} → {a['Available_Seats']} (Max {a['Max_Seats']})"

            elif action_id == "reassign-seat":
                seat_id = int(data["seat_assignment_id"])
                new_uid = int(data["user_id"])
                seat = _fetch_all(cur, "SELECT Seat_Assignment_ID, Subscription_ID, User_ID, Released_At FROM syn_seat_assignment WHERE Seat_Assignment_ID = %s;", (seat_id,))
                if not seat or seat[0]["Released_At"] is not None:
                    raise ValueError("Active seat assignment not found.")
                sub_id = seat[0]["Subscription_ID"]
                old_uid = seat[0]["User_ID"]
                before_rows = _fetch_all(cur, "SELECT * FROM v_seats_available WHERE Subscription_ID = %s;", (sub_id,))
                if before_rows[0]["Max_Seats"] <= 0:
                    raise ValueError("Subscription has no seats configured.")
                if before_rows[0]["Available_Seats"] < 0:
                    raise ValueError("Subscription is over its Max_Seats limit — release a seat first.")
                sql_text = """UPDATE syn_seat_assignment
SET User_ID = %s, Assigned_At = NOW()
WHERE Seat_Assignment_ID = %s AND Released_At IS NULL;"""
                cur.execute(sql_text, (new_uid, seat_id))
                rows_changed = cur.rowcount
                if rows_changed == 0 or old_uid == new_uid:
                    raise ValueError("0 rows changed — choose a different user to reassign this seat.")
                after_rows = _fetch_all(cur, "SELECT * FROM v_seats_available WHERE Subscription_ID = %s;", (sub_id,))
                b, a = before_rows[0], after_rows[0]
                calc = f"Seat #{seat_id} reassigned User {old_uid} → User {new_uid}; Active/Max seats {b['Active_Seats']}/{b['Max_Seats']} → {a['Active_Seats']}/{a['Max_Seats']} (Available {a['Available_Seats']})"

            elif action_id == "adjust-plan-prices":
                pct = float(data["percent"])
                ptype = (data.get("plan_type") or "").strip()
                if pct < -90 or pct > 500:
                    raise ValueError("Percent change must be between -90% and +500%.")
                if ptype:
                    before_rows = _fetch_all(cur, "SELECT * FROM v_plan_prices WHERE Plan_Type = %s ORDER BY Plan_ID;", (ptype,))
                else:
                    before_rows = _fetch_all(cur, "SELECT * FROM v_plan_prices ORDER BY Plan_ID;")
                if not before_rows:
                    raise ValueError("No matching plans found.")
                sql_text = """UPDATE syn_subscription_plan
SET Price = ROUND(Price * (1 + %s / 100), 2)
WHERE (%s = '' OR Plan_Type = %s);"""
                cur.execute(sql_text, (pct, ptype, ptype))
                rows_changed = cur.rowcount
                if rows_changed == 0:
                    raise ValueError("0 rows changed.")
                if ptype:
                    after_rows = _fetch_all(cur, "SELECT * FROM v_plan_prices WHERE Plan_Type = %s ORDER BY Plan_ID;", (ptype,))
                else:
                    after_rows = _fetch_all(cur, "SELECT * FROM v_plan_prices ORDER BY Plan_ID;")
                b0, a0 = before_rows[0], after_rows[0]
                diff0 = round(float(a0["Price"]) - float(b0["Price"]), 2)
                scope_lbl = ptype if ptype else "all plans"
                calc = f"Adjusted {rows_changed} plan(s) ({scope_lbl}) by {pct:+.2f}%. Example ({b0['Plan_Name']}): {b0['Price']:.2f} → {a0['Price']:.2f} (diff {diff0:+.2f})"

            elif action_id == "close-reading-session":
                sid = int(data["session_id"])
                before_rows = _fetch_all(cur, "SELECT * FROM v_session_length WHERE Session_ID = %s;", (sid,))
                if not before_rows:
                    raise ValueError("Reading session not found.")
                if u["tier"] == "USER" and before_rows[0]["User_ID"] != u["user_id"]:
                    raise PermissionError("You can only close your own reading sessions.")
                end_str = (data.get("end_time") or "").strip() or datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                sql_text = "UPDATE syn_reading_session SET End_Time = %s WHERE Session_ID = %s;"
                cur.execute(sql_text, (end_str, sid))
                rows_changed = cur.rowcount
                if rows_changed == 0:
                    raise ValueError("0 rows changed — end time matches existing value.")
                after_rows = _fetch_all(cur, "SELECT * FROM v_session_length WHERE Session_ID = %s;", (sid,))
                b, a = before_rows[0], after_rows[0]
                calc = f"Start {a['Start_Time']} → End {a['End_Time']} = {a['Session_Length_Minutes']} min (was {b['Session_Length_Minutes']} min)"

            elif action_id == "moderate-review":
                rev_id = int(data["review_id"])
                decision = data.get("action_type")
                reason = (data.get("reason") or "Updated via Quick Updates").strip()[:500]
                if decision not in ("Approve", "Reject", "Flag"):
                    raise ValueError("Decision must be Approve, Reject, or Flag.")
                rev = _fetch_all(cur, "SELECT Review_ID, Resource_ID FROM syn_review WHERE Review_ID = %s;", (rev_id,))
                if not rev:
                    raise ValueError("Review not found.")
                res_id = rev[0]["Resource_ID"]
                before_rows = _fetch_all(cur, "SELECT * FROM v_resource_rating WHERE Resource_ID = %s;", (res_id,))
                sql_text = """UPDATE syn_moderation_action
SET Action_Type = %s, Reason = %s, Action_Time = NOW(), User_ID = %s
WHERE Review_ID = %s;"""
                cur.execute(sql_text, (decision, reason, u["user_id"], rev_id))
                rows_changed = cur.rowcount
                if rows_changed == 0:
                    raise ValueError("0 rows changed — review has no moderation row to update.")
                after_rows = _fetch_all(cur, "SELECT * FROM v_resource_rating WHERE Resource_ID = %s;", (res_id,))
                b, a = before_rows[0], after_rows[0]
                calc = f"Review #{rev_id} set to '{decision}'. Approved reviews: {b['Approved_Review_Count']} → {a['Approved_Review_Count']}; Avg rating: {b['Approved_Avg_Rating']} → {a['Approved_Avg_Rating']}"

            elif action_id == "resolve-takedown":
                td_id = int(data["takedown_id"])
                before_rows = _fetch_all(cur, "SELECT * FROM v_takedown_age WHERE Takedown_ID = %s;", (td_id,))
                if not before_rows:
                    raise ValueError("Takedown request not found.")
                sql_text = """UPDATE syn_takedown_request
SET Request_Status = 'Resolved', Decided_At = NOW()
WHERE Takedown_ID = %s AND Request_Status = 'Open';"""
                cur.execute(sql_text, (td_id,))
                rows_changed = cur.rowcount
                if rows_changed == 0:
                    raise ValueError("0 rows changed — takedown request is not Open.")
                after_rows = _fetch_all(cur, "SELECT * FROM v_takedown_age WHERE Takedown_ID = %s;", (td_id,))
                b, a = before_rows[0], after_rows[0]
                calc = f"Takedown #{td_id} resolved ({a['Days_Open']} days open). Open remaining: {b['Open_Requests_Remaining']} - 1 = {a['Open_Requests_Remaining']}"

            elif action_id == "close-incident":
                inc_id = int(data["incident_id"])
                before_rows = _fetch_all(cur, "SELECT * FROM v_incident_summary WHERE Incident_ID = %s;", (inc_id,))
                if not before_rows:
                    raise ValueError("Incident not found.")
                sql_text = """UPDATE syn_incident
SET Status = 'Closed', Resolved_At = NOW()
WHERE Incident_ID = %s AND Status = 'Open';"""
                cur.execute(sql_text, (inc_id,))
                rows_changed = cur.rowcount
                if rows_changed == 0:
                    raise ValueError("0 rows changed — incident is already Closed.")
                after_rows = _fetch_all(cur, "SELECT * FROM v_incident_summary WHERE Incident_ID = %s;", (inc_id,))
                b, a = before_rows[0], after_rows[0]
                calc = f"Incident {a['Incident_Code']} closed (Highest CVSS {a['Highest_CVSS_Score']}). Open incidents: {b['Open_Incidents_Count']} - 1 = {a['Open_Incidents_Count']}"

            if dry_run:
                conn.rollback()
            else:
                conn.commit()

            return jsonify({
                "ok": True,
                "action": action["title"],
                "view": action["view"],
                "synonyms": action["synonyms"],
                "rows_changed": rows_changed,
                "before": before_rows,
                "after": after_rows,
                "calculation": calc,
                "sql": sql_text,
                "rolled_back": dry_run,
            })
    except PermissionError as pe:
        conn.rollback()
        return jsonify({"error": str(pe)}), 403
    except (ValueError, KeyError) as ve:
        conn.rollback()
        return jsonify({"error": str(ve)}), 400
    except Exception as exc:
        conn.rollback()
        return jsonify({"error": f"Database error: {exc}"}), 500
    finally:
        conn.close()
