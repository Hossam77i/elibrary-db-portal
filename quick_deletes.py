"""Simple DELETE buttons blueprint — 6 leaf-table deletes inside transactions."""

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


def _conn():
    from app import DB_CONFIG
    return pymysql.connect(**DB_CONFIG, autocommit=False)


def _fetch(cur, sql, params=None):
    if params:
        cur.execute(sql, params)
    else:
        cur.execute(sql)
    return cur.fetchall()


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

    return jsonify({
        "actions": allowed,
        "options": {
            "bookmarks": bookmarks,
            "favorites": favorites,
            "notifications": notifications,
            "searches": searches,
            "resource_tags": resource_tags,
            "seats": seats,
        },
    })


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
