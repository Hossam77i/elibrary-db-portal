"""Simple DELETE buttons blueprint — 6 shortcut deletes + dynamic DELETE for ALL 116 tables."""

from datetime import date, datetime
from decimal import Decimal

import pymysql
from flask import Blueprint, jsonify, request, session

delete_bp = Blueprint("quick_deletes", __name__)

DELETE_ACTIONS = [
    {
        "id": "delete-bookmark",
        "num": 1,
        "title": "Delete a Bookmark",
        "synonym": "syn_bookmark",
        "roles": ["USER", "STAFF", "ADMIN"],
        "description": "Deletes a single saved bookmark row.",
        "source": "bookmarks",
    },
    {
        "id": "delete-favorite",
        "num": 2,
        "title": "Delete a Favorite",
        "synonym": "syn_favorite",
        "roles": ["USER", "STAFF", "ADMIN"],
        "description": "Removes a resource from a user's favorites.",
        "source": "favorites",
    },
    {
        "id": "delete-notification",
        "num": 3,
        "title": "Delete a Notification",
        "synonym": "syn_notification",
        "roles": ["USER", "STAFF", "ADMIN"],
        "description": "Deletes a notification record.",
        "source": "notifications",
    },
    {
        "id": "delete-search-query",
        "num": 4,
        "title": "Delete a Search Log",
        "synonym": "syn_search_query",
        "roles": ["USER", "STAFF", "ADMIN"],
        "description": "Removes a saved search query history row.",
        "source": "searches",
    },
    {
        "id": "delete-resource-tag",
        "num": 5,
        "title": "Remove a Resource Tag",
        "synonym": "syn_resource_tag",
        "roles": ["STAFF", "ADMIN"],
        "description": "Deletes a tag link from a resource.",
        "source": "resource_tags",
    },
    {
        "id": "delete-seat-assignment",
        "num": 6,
        "title": "Delete a Seat Assignment",
        "synonym": "syn_seat_assignment",
        "roles": ["STAFF", "ADMIN"],
        "description": "Deletes a seat assignment row.",
        "source": "seats",
    },
]

DELETE_MAP = {a["id"]: a for a in DELETE_ACTIONS}

SENSITIVE_TABLES = {
    "USER", "ROLE", "PERMISSION", "Role_Permission", "USER_PHONE",
    "USER_NOTIFICATION_PREFERENCE", "ACTIVITY_LOG",
}
SECURITY_TABLES = {
    "ANALYST", "INVESTIGATION", "EVIDENCE", "INCIDENT",
    "VULNERABILITY", "CVSS_RATING", "DEVICE_VULNERABILITY", "Incident_Vulnerability",
}
BILLING_TABLES = {
    "PAYMENT", "INVOICE", "REFUND", "SUBSCRIPTION", "SUBSCRIPTION_PLAN",
    "PLAN_TYPE", "PROMO_CODE", "Promo_Plan", "HOLDS", "PURCHASES", "REDEEMS",
    "ACQUISITION", "SOURCE", "LICENSE_AGREEMENT", "RIGHTS_HOLDER",
}


def _can_delete_table(tier, table_name):
    if tier == "ADMIN":
        return True
    if tier == "SECURITY":
        return table_name not in BILLING_TABLES and table_name not in {"USER", "ROLE", "PERMISSION", "Role_Permission"}
    if tier == "STAFF":
        return table_name not in SECURITY_TABLES and table_name not in SENSITIVE_TABLES
    return False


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


def _conn():
    from app import DB_CONFIG
    return pymysql.connect(**DB_CONFIG, autocommit=False)


def _fetch(cur, sql, params=None):
    if params:
        cur.execute(sql, params)
    else:
        cur.execute(sql)
    return cur.fetchall()


def _valid_base_tables(cur):
    rows = _fetch(
        cur,
        "SELECT TABLE_NAME FROM information_schema.tables "
        "WHERE table_schema='elibrary' AND table_type='BASE TABLE' ORDER BY TABLE_NAME;",
    )
    return [r["TABLE_NAME"] for r in rows]


def _table_pk_cols(cur, table_name):
    rows = _fetch(
        cur,
        "SELECT COLUMN_NAME FROM information_schema.key_column_usage "
        "WHERE table_schema='elibrary' AND table_name=%s AND CONSTRAINT_NAME='PRIMARY' "
        "ORDER BY ORDINAL_POSITION;",
        (table_name,),
    )
    return [r["COLUMN_NAME"] for r in rows]


@delete_bp.route("/api/quick-deletes/meta")
def delete_meta():
    u = session.get("user")
    if not u:
        return jsonify({"error": "Authentication required"}), 401
    tier, uid = u["tier"], u["user_id"]
    allowed = [a for a in DELETE_ACTIONS if tier in a["roles"]]

    with _conn() as conn:
        with conn.cursor() as cur:
            if tier == "USER":
                bookmarks = _fetch(cur, "SELECT Bookmark_ID AS id, CONCAT('#', Bookmark_ID, ' — ', Label) AS label FROM syn_bookmark WHERE User_ID = %s ORDER BY Bookmark_ID;", (uid,))
                favorites = _fetch(cur, "SELECT CONCAT(f.User_ID, ':', f.Resource_ID) AS id, CONCAT('User ', f.User_ID, ' — ', r.Title) AS label FROM syn_favorite f JOIN RESOURCE r ON f.Resource_ID = r.Resource_ID WHERE f.User_ID = %s ORDER BY f.Resource_ID;", (uid,))
                notifications = _fetch(cur, "SELECT Notification_ID AS id, CONCAT('#', Notification_ID, ' — ', Message) AS label FROM syn_notification WHERE User_ID = %s ORDER BY Notification_ID;", (uid,))
                searches = _fetch(cur, "SELECT Query_ID AS id, CONCAT('#', Query_ID, ' — ', Search_Text) AS label FROM syn_search_query WHERE User_ID = %s ORDER BY Query_ID;", (uid,))
            else:
                bookmarks = _fetch(cur, "SELECT Bookmark_ID AS id, CONCAT('#', Bookmark_ID, ' (User ', User_ID, ') — ', Label) AS label FROM syn_bookmark ORDER BY Bookmark_ID;")
                favorites = _fetch(cur, "SELECT CONCAT(f.User_ID, ':', f.Resource_ID) AS id, CONCAT('User ', f.User_ID, ' — ', r.Title) AS label FROM syn_favorite f JOIN RESOURCE r ON f.Resource_ID = r.Resource_ID ORDER BY f.User_ID, f.Resource_ID;")
                notifications = _fetch(cur, "SELECT Notification_ID AS id, CONCAT('#', Notification_ID, ' (User ', User_ID, ') — ', Message) AS label FROM syn_notification ORDER BY Notification_ID;")
                searches = _fetch(cur, "SELECT Query_ID AS id, CONCAT('#', Query_ID, ' (User ', User_ID, ') — ', Search_Text) AS label FROM syn_search_query ORDER BY Query_ID;")

            resource_tags = _fetch(cur, "SELECT CONCAT(rt.Resource_ID, ':', rt.Tag_ID) AS id, CONCAT(r.Title, ' — #', t.Tag_Name) AS label FROM syn_resource_tag rt JOIN RESOURCE r ON rt.Resource_ID = r.Resource_ID JOIN TAG t ON rt.Tag_ID = t.Tag_ID ORDER BY rt.Resource_ID, rt.Tag_ID;")
            seats = _fetch(cur, "SELECT Seat_Assignment_ID AS id, CONCAT('Seat #', Seat_Assignment_ID, ' (Sub #', Subscription_ID, ' — User ', User_ID, ')') AS label FROM syn_seat_assignment ORDER BY Seat_Assignment_ID;")
            all_tables = [t for t in _valid_base_tables(cur) if _can_delete_table(tier, t)]

    return jsonify({
        "actions": allowed,
        "all_tables": all_tables,
        "options": {
            "bookmarks": bookmarks,
            "favorites": favorites,
            "notifications": notifications,
            "searches": searches,
            "resource_tags": resource_tags,
            "seats": seats,
        },
    })


@delete_bp.route("/api/quick-deletes/table/<table_name>/rows")
def table_delete_rows(table_name):
    u = session.get("user")
    if not u:
        return jsonify({"error": "Authentication required"}), 401
    if not _can_delete_table(u["tier"], table_name):
        return jsonify({"error": f"Access denied to `{table_name}` for {u['tier']}."}), 403

    with _conn() as conn:
        with conn.cursor() as cur:
            valid = set(_valid_base_tables(cur))
            if table_name not in valid:
                return jsonify({"error": "Table not found"}), 404
            pk_cols = _table_pk_cols(cur, table_name)
            if not pk_cols:
                return jsonify({"error": f"Table `{table_name}` has no primary key."}), 400
            rows = _fetch(cur, f"SELECT * FROM `{table_name}` LIMIT 100;")
            items = []
            for r in rows:
                pk_vals = {k: _ser(r[k]) for k in pk_cols}
                # Build compact preview label (hide Password_Hash)
                preview_parts = []
                for k, v in r.items():
                    if k == "Password_Hash" or k in pk_cols or v is None:
                        continue
                    s = str(_ser(v))
                    preview_parts.append(f"{k}={s[:28]}")
                    if len(preview_parts) >= 2:
                        break
                pk_str = ", ".join(f"{k}={pk_vals[k]}" for k in pk_cols)
                lbl = f"{pk_str}" + (f" ({' · '.join(preview_parts)})" if preview_parts else "")
                items.append({"pk": pk_vals, "label": lbl})
            total = _fetch(cur, f"SELECT COUNT(*) AS c FROM `{table_name}`;")[0]["c"]

    return jsonify({"table": table_name, "pk_cols": pk_cols, "total_rows": total, "rows": items})


@delete_bp.route("/api/quick-deletes/table/<table_name>", methods=["POST"])
def delete_any_table_row(table_name):
    u = session.get("user")
    if not u:
        return jsonify({"error": "Authentication required"}), 401
    if not _can_delete_table(u["tier"], table_name):
        return jsonify({"error": f"Access denied to `{table_name}` for {u['tier']}."}), 403

    data = request.get_json(silent=True) or {}
    pk = data.get("pk") or {}
    dry_run = bool(data.get("dry_run", False))

    conn = _conn()
    try:
        conn.begin()
        with conn.cursor() as cur:
            valid = set(_valid_base_tables(cur))
            if table_name not in valid:
                return jsonify({"error": "Table not found"}), 404
            pk_cols = _table_pk_cols(cur, table_name)
            if not pk_cols or any(c not in pk for c in pk_cols):
                return jsonify({"error": "Missing primary key values."}), 400

            before_cnt = _fetch(cur, f"SELECT COUNT(*) AS c FROM `{table_name}`;")[0]["c"]
            where_sql = " AND ".join(f"`{c}` = %s" for c in pk_cols)
            params = [pk[c] for c in pk_cols]
            sql = f"DELETE FROM `{table_name}` WHERE {where_sql};"
            cur.execute(sql, params)
            rows_deleted = cur.rowcount
            if rows_deleted == 0:
                raise ValueError("0 rows deleted — record not found.")
            after_cnt = _fetch(cur, f"SELECT COUNT(*) AS c FROM `{table_name}`;")[0]["c"]

            if dry_run:
                conn.rollback()
            else:
                conn.commit()

            return jsonify({
                "ok": True,
                "action": f"Delete from {table_name}",
                "synonym": table_name,
                "rows_changed": rows_deleted,
                "before": [{"Table": table_name, "Row_Count": before_cnt}],
                "after": [{"Table": table_name, "Row_Count": after_cnt}],
                "calculation": f"Rows in `{table_name}`: {before_cnt} - {rows_deleted} = {after_cnt}",
                "sql": sql,
                "rolled_back": dry_run,
            })
    except pymysql.err.IntegrityError as ie:
        conn.rollback()
        return jsonify({
            "error": f"Cannot delete from `{table_name}`: this row is referenced by child records (FK constraint). Delete child rows first. ({ie.args[0]})"
        }), 409
    except (ValueError, KeyError) as ve:
        conn.rollback()
        return jsonify({"error": str(ve)}), 400
    except Exception as exc:
        conn.rollback()
        return jsonify({"error": f"Database error: {exc}"}), 500
    finally:
        conn.close()


@delete_bp.route("/api/quick-deletes/<action_id>", methods=["POST"])
def run_delete(action_id):
    u = session.get("user")
    if not u:
        return jsonify({"error": "Authentication required"}), 401
    action = DELETE_MAP.get(action_id)
    if not action:
        return jsonify({"error": "Unknown delete action"}), 404
    if u["tier"] not in action["roles"]:
        return jsonify({"error": f"Access denied for role {u['role_name']} ({u['tier']})."}), 403

    data = request.get_json(silent=True) or {}
    target_id = str(data.get("target_id") or "").strip()
    dry_run = bool(data.get("dry_run", False))
    if not target_id:
        return jsonify({"error": "Please select a record to delete."}), 400

    syn = action["synonym"]
    tier, uid = u["tier"], u["user_id"]

    conn = _conn()
    try:
        conn.begin()
        with conn.cursor() as cur:
            before_cnt = _fetch(cur, f"SELECT COUNT(*) AS c FROM `{syn}`;")[0]["c"]

            if action_id == "delete-bookmark":
                if tier == "USER":
                    sql = "DELETE FROM syn_bookmark WHERE Bookmark_ID = %s AND User_ID = %s;"
                    cur.execute(sql, (int(target_id), uid))
                else:
                    sql = "DELETE FROM syn_bookmark WHERE Bookmark_ID = %s;"
                    cur.execute(sql, (int(target_id),))

            elif action_id == "delete-favorite":
                f_uid, f_rid = [int(x) for x in target_id.split(":")]
                if tier == "USER" and f_uid != uid:
                    raise PermissionError("You can only delete your own favorites.")
                sql = "DELETE FROM syn_favorite WHERE User_ID = %s AND Resource_ID = %s;"
                cur.execute(sql, (f_uid, f_rid))

            elif action_id == "delete-notification":
                if tier == "USER":
                    sql = "DELETE FROM syn_notification WHERE Notification_ID = %s AND User_ID = %s;"
                    cur.execute(sql, (int(target_id), uid))
                else:
                    sql = "DELETE FROM syn_notification WHERE Notification_ID = %s;"
                    cur.execute(sql, (int(target_id),))

            elif action_id == "delete-search-query":
                if tier == "USER":
                    sql = "DELETE FROM syn_search_query WHERE Query_ID = %s AND User_ID = %s;"
                    cur.execute(sql, (int(target_id), uid))
                else:
                    sql = "DELETE FROM syn_search_query WHERE Query_ID = %s;"
                    cur.execute(sql, (int(target_id),))

            elif action_id == "delete-resource-tag":
                r_id, t_id = [int(x) for x in target_id.split(":")]
                sql = "DELETE FROM syn_resource_tag WHERE Resource_ID = %s AND Tag_ID = %s;"
                cur.execute(sql, (r_id, t_id))

            elif action_id == "delete-seat-assignment":
                sql = "DELETE FROM syn_seat_assignment WHERE Seat_Assignment_ID = %s;"
                cur.execute(sql, (int(target_id),))

            rows_deleted = cur.rowcount
            if rows_deleted == 0:
                raise ValueError("0 rows deleted — record not found or unauthorized.")

            after_cnt = _fetch(cur, f"SELECT COUNT(*) AS c FROM `{syn}`;")[0]["c"]

            if dry_run:
                conn.rollback()
            else:
                conn.commit()

            return jsonify({
                "ok": True,
                "action": action["title"],
                "synonym": syn,
                "rows_changed": rows_deleted,
                "before": [{"Table": syn, "Row_Count": before_cnt}],
                "after": [{"Table": syn, "Row_Count": after_cnt}],
                "calculation": f"Rows in {syn}: {before_cnt} - {rows_deleted} = {after_cnt}",
                "sql": sql,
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
