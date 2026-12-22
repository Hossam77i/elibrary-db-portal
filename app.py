#!/usr/bin/env python3
"""Role-based Flask web UI for the E-Library MariaDB database.

Features:
- SQL-backed authentication using USER.Email + USER.Password_Hash (SHA2(..., 256))
- Role-based access control (ADMIN, SECURITY, STAFF, USER) enforced server-side
- Dual-button query sidebar: Run Report + Show SQL (pinned bottom-right SQL viewer)
- Printable reports & CSV export
- Personal user-scoped SQL reports (WHERE User_ID = %s)
- Role-filtered table browser (zero schema changes)
"""

import csv
import io
import os
import secrets
from datetime import date, datetime
from decimal import Decimal
from functools import wraps

import pymysql
from pymysql.cursors import DictCursor
from flask import (
    Flask,
    Response,
    jsonify,
    redirect,
    render_template,
    request,
    session,
    url_for,
)

app = Flask(__name__)
app.secret_key = os.environ.get("ELIB_SECRET_KEY") or secrets.token_hex(32)
app.config.update(
    SESSION_COOKIE_HTTPONLY=True,
    SESSION_COOKIE_SAMESITE="Lax",
)

DB_CONFIG = {
    "host": os.environ.get("ELIB_DB_HOST", "127.0.0.1"),
    "port": int(os.environ.get("ELIB_DB_PORT", "3306")),
    "user": os.environ.get("ELIB_DB_USER", "elibrary"),
    "password": os.environ.get("ELIB_DB_PASS", "elibrary"),
    "database": os.environ.get("ELIB_DB_NAME", "elibrary"),
    "charset": "utf8mb4",
    "cursorclass": DictCursor,
}

# Map ROLE.Role_Name -> access tier (without altering the schema)
ROLE_TIERS = {
    "System Admin": "ADMIN",
    "Institution Admin": "ADMIN",
    "Senior Librarian": "ADMIN",
    "Security Analyst": "SECURITY",
    "Compliance Officer": "SECURITY",
    "Librarian": "STAFF",
    "Archivist": "STAFF",
    "Cataloger": "STAFF",
    "Editor": "STAFF",
    "Moderator": "STAFF",
    "Curator": "STAFF",
    "Acquisitions": "STAFF",
    "Licensing": "STAFF",
    "Billing": "STAFF",
    "Support": "STAFF",
    "Reader": "USER",
    "Student": "USER",
    "Faculty": "USER",
    "Researcher": "USER",
    "Guest": "USER",
}

ALL_TIERS = ["USER", "STAFF", "SECURITY", "ADMIN"]
STAFF_UP = ["STAFF", "ADMIN"]
STAFF_SEC_ADMIN = ["STAFF", "SECURITY", "ADMIN"]
SEC_ADMIN = ["SECURITY", "ADMIN"]
ADMIN_ONLY = ["ADMIN"]

# Tables blocked from browsing per tier (ADMIN can browse all 115 tables; Password_Hash is always masked)
SENSITIVE_USER_TABLES = {
    "USER", "ROLE", "PERMISSION", "HAS_PERMISSION", "USER_PHONE",
    "USER_NOTIFICATION_PREFERENCE", "ACTIVITY_LOG",
}
BILLING_TABLES = {
    "PAYMENT", "INVOICE", "REFUND", "SUBSCRIPTION", "SUBSCRIPTION_PLAN",
    "PLAN_TYPE", "PROMO_CODE", "APPLIES_TO", "HOLDS", "PURCHASES", "REDEEMS",
    "ACQUISITION", "SOURCE", "LICENSE_AGREEMENT", "RIGHTS_HOLDER",
}
SECURITY_TABLES = {
    "ANALYST", "INVESTIGATION", "EVIDENCE", "INCIDENT",
    "VULNERABILITY", "CVSS_RATING", "DEVICE_VULNERABILITY", "LINKED_TO",
}

LOGIN_SQL_TEMPLATE = """SELECT u.User_ID, u.First_Name, u.Last_Name, u.Email,
       u.Account_Status, r.Role_ID, r.Role_Name
FROM USER u
JOIN ROLE r ON u.Role_ID = r.Role_ID
WHERE u.Email = %s
  AND u.Password_Hash = SHA2(%s, 256);"""


def get_conn():
    return pymysql.connect(**DB_CONFIG)


def serialize_value(val):
    if isinstance(val, Decimal):
        return float(val)
    if isinstance(val, (datetime, date)):
        return val.isoformat(sep=" ") if isinstance(val, datetime) else val.isoformat()
    if isinstance(val, bytes):
        return val.decode("utf-8", errors="replace")
    return val


def run_select(sql, params=None):
    with get_conn() as conn:
        with conn.cursor() as cur:
            cur.execute(sql, params or ())
            rows = cur.fetchall()
            cols = [desc[0] for desc in cur.description] if cur.description else []
            clean_rows = [{k: serialize_value(v) for k, v in row.items()} for row in rows]
            return cols, clean_rows


def current_user():
    return session.get("user")


def login_required(fn):
    @wraps(fn)
    def wrapper(*args, **kwargs):
        if not current_user():
            if request.path.startswith("/api/"):
                return jsonify({"error": "Authentication required"}), 401
            return redirect(url_for("login_page"))
        return fn(*args, **kwargs)
    return wrapper


def can_browse_table(tier, table_name):
    if tier == "ADMIN":
        return True
    if tier == "SECURITY":
        return table_name not in BILLING_TABLES and table_name not in {"USER", "ROLE", "PERMISSION", "HAS_PERMISSION"}
    if tier == "STAFF":
        return table_name not in SECURITY_TABLES and table_name not in SENSITIVE_USER_TABLES
    return False


# Personal (logged-in user) queries + 47 preset system queries with explicit RBAC tiers.
# Any query with user_scoped=True passes (user["user_id"],) as the SQL parameter.
QUERIES = [
    # --- My Account (all logged-in roles, filtered by current User_ID) ---
    {
        "id": "my-profile",
        "category": "My Account",
        "label": "My Profile & Role",
        "description": "Displays your account profile, role, and assigned permission from SQL.",
        "roles": ALL_TIERS,
        "user_scoped": True,
        "sql": """SELECT u.User_ID, CONCAT(u.First_Name, ' ', u.Last_Name) AS Full_Name,
       u.Email, u.Registration_Date, u.Account_Status, r.Role_Name,
       GROUP_CONCAT(p.Permission_Name ORDER BY p.Permission_Name SEPARATOR ', ') AS Permissions
FROM USER u
JOIN ROLE r ON u.Role_ID = r.Role_ID
LEFT JOIN HAS_PERMISSION hp ON r.Role_ID = hp.Role_ID
LEFT JOIN PERMISSION p ON hp.Permission_ID = p.Permission_ID
WHERE u.User_ID = %s
GROUP BY u.User_ID, u.First_Name, u.Last_Name, u.Email, u.Registration_Date, u.Account_Status, r.Role_Name;""",
    },
    {
        "id": "my-loans",
        "category": "My Account",
        "label": "My Loans",
        "description": "Shows resources you have borrowed and their return status.",
        "roles": ALL_TIERS,
        "user_scoped": True,
        "sql": """SELECT l.Loan_ID, r.Title, l.Issue_Date, l.Due_Date, l.Return_Date, l.Loan_Status
FROM LOAN l
JOIN RESOURCE r ON l.Resource_ID = r.Resource_ID
WHERE l.User_ID = %s
ORDER BY l.Issue_Date DESC;""",
    },
    {
        "id": "my-holds",
        "category": "My Account",
        "label": "My Holds",
        "description": "Shows holds currently placed under your account.",
        "roles": ALL_TIERS,
        "user_scoped": True,
        "sql": """SELECT h.Hold_ID, r.Title, h.Placed_At, h.Expires_At, h.Hold_Status
FROM HOLD h
JOIN RESOURCE r ON h.Resource_ID = r.Resource_ID
WHERE h.User_ID = %s
ORDER BY h.Placed_At DESC;""",
    },
    {
        "id": "my-downloads",
        "category": "My Account",
        "label": "My Downloads",
        "description": "Lists resources you downloaded along with download timestamps.",
        "roles": ALL_TIERS,
        "user_scoped": True,
        "sql": """SELECT d.Download_ID, r.Title, d.File_No, d.Downloaded_At
FROM DOWNLOAD d
JOIN RESOURCE r ON d.Resource_ID = r.Resource_ID
WHERE d.User_ID = %s
ORDER BY d.Downloaded_At DESC;""",
    },
    {
        "id": "my-bookmarks",
        "category": "My Account",
        "label": "My Bookmarks",
        "description": "Lists all bookmarks saved under your account.",
        "roles": ALL_TIERS,
        "user_scoped": True,
        "sql": """SELECT b.Bookmark_ID, r.Title, b.Label, b.Position_Type, b.Position_Value, b.Created_At
FROM BOOKMARK b
JOIN RESOURCE r ON b.Resource_ID = r.Resource_ID
WHERE b.User_ID = %s
ORDER BY b.Created_At DESC;""",
    },
    {
        "id": "my-notifications",
        "category": "My Account",
        "label": "My Notifications",
        "description": "Shows system and reminder notifications sent to you.",
        "roles": ALL_TIERS,
        "user_scoped": True,
        "sql": """SELECT Notification_ID, Type, Message, Created_At, Read_At
FROM NOTIFICATION
WHERE User_ID = %s
ORDER BY Created_At DESC;""",
    },
    {
        "id": "my-subscriptions",
        "category": "My Account",
        "label": "My Subscriptions & Invoices",
        "description": "Shows subscriptions held by your account and associated invoices.",
        "roles": ALL_TIERS,
        "user_scoped": True,
        "sql": """SELECT s.Subscription_ID, sp.Plan_Name, s.Start_Date, s.End_Date, s.Agreed_Price,
       i.Invoice_Number, i.Total_Amount, i.Due_Date
FROM HOLDS h
JOIN SUBSCRIPTION s ON h.Subscription_ID = s.Subscription_ID
JOIN SUBSCRIPTION_PLAN sp ON s.Plan_ID = sp.Plan_ID
LEFT JOIN INVOICE i ON s.Subscription_ID = i.Subscription_ID
WHERE h.User_ID = %s
ORDER BY s.Start_Date DESC;""",
    },

    # --- Catalog & Resources (all roles) ---
    {
        "id": "top-resources-authors",
        "category": "Catalog & Resources",
        "label": "Top Resources with Most Authors",
        "description": "Shows which resources have the highest number of contributing authors.",
        "roles": ALL_TIERS,
        "sql": """SELECT r.Title, COUNT(c.Author_ID) AS Author_Count
FROM RESOURCE r
JOIN CONTRIBUTES_TO c ON r.Resource_ID = c.Resource_ID
GROUP BY r.Resource_ID, r.Title
ORDER BY Author_Count DESC
LIMIT 10;""",
    },
    {
        "id": "authors-list",
        "category": "Catalog & Resources",
        "label": "Authors List (Full Name)",
        "description": "Lists unique authors with their concatenated full name and nationality.",
        "roles": ALL_TIERS,
        "sql": """SELECT DISTINCT CONCAT(First_Name, ' ', Last_Name) AS Full_Name, Nationality
FROM AUTHOR
ORDER BY Full_Name;""",
    },
    {
        "id": "authors-resource-count",
        "category": "Catalog & Resources",
        "label": "Authors by Resource Count",
        "description": "Counts how many resources each author has contributed to.",
        "roles": ALL_TIERS,
        "sql": """SELECT a.Author_ID, CONCAT(a.First_Name, ' ', a.Last_Name) AS Author_Name, COUNT(c.Resource_ID) AS Total_Resources
FROM AUTHOR a
JOIN CONTRIBUTES_TO c ON a.Author_ID = c.Author_ID
GROUP BY a.Author_ID, a.First_Name, a.Last_Name
ORDER BY Total_Resources DESC;""",
    },
    {
        "id": "resources-publishers-categories",
        "category": "Catalog & Resources",
        "label": "Resources, Publishers & Categories",
        "description": "Displays each resource alongside its publisher and category.",
        "roles": ALL_TIERS,
        "sql": """SELECT r.Title, p.Name AS Publisher, cat.Category_Name
FROM RESOURCE r
JOIN PUBLISHES pub ON r.Resource_ID = pub.Resource_ID
JOIN PUBLISHER p ON pub.Publisher_ID = p.Publisher_ID
JOIN BELONGS_TO b ON r.Resource_ID = b.Resource_ID
JOIN CATEGORY cat ON b.Category_ID = cat.Category_ID
ORDER BY r.Title;""",
    },
    {
        "id": "available-after-2015",
        "category": "Catalog & Resources",
        "label": "Available Resources After 2015",
        "description": "Filters resources that are currently available and published after 2015.",
        "roles": ALL_TIERS,
        "sql": """SELECT Title, Resource_Type, Publication_Year, Edition
FROM RESOURCE
WHERE Status = 'Available' AND Publication_Year > 2015
ORDER BY Publication_Year DESC;""",
    },
    {
        "id": "resources-per-category",
        "category": "Catalog & Resources",
        "label": "Resource Count per Category",
        "description": "Counts how many resources belong to each category.",
        "roles": ALL_TIERS,
        "sql": """SELECT cat.Category_Name, COUNT(b.Resource_ID) AS Resource_Count
FROM CATEGORY cat
JOIN BELONGS_TO b ON cat.Category_ID = b.Category_ID
GROUP BY cat.Category_ID, cat.Category_Name
HAVING COUNT(b.Resource_ID) >= 1
ORDER BY Resource_Count DESC;""",
    },
    {
        "id": "languages-library",
        "category": "Catalog & Resources",
        "label": "Languages in the Library",
        "description": "Counts how many resources are available in each language.",
        "roles": ALL_TIERS,
        "sql": """SELECT l.Language_Code, l.Language_Name, COUNT(il.Resource_ID) AS Resource_Count
FROM LANGUAGE l
JOIN IN_LANGUAGE il ON l.Language_Code = il.Language_Code
GROUP BY l.Language_Code, l.Language_Name
ORDER BY Resource_Count DESC;""",
    },
    {
        "id": "chapters-per-resource",
        "category": "Catalog & Resources",
        "label": "Chapters per Resource",
        "description": "Counts how many chapters each resource has.",
        "roles": ALL_TIERS,
        "sql": """SELECT r.Resource_ID, r.Title, COUNT(ch.Chapter_No) AS Total_Chapters
FROM RESOURCE r
JOIN CHAPTER ch ON r.Resource_ID = ch.Resource_ID
GROUP BY r.Resource_ID, r.Title
ORDER BY Total_Chapters DESC;""",
    },
    {
        "id": "series-resource-count",
        "category": "Catalog & Resources",
        "label": "Series by Resource Count",
        "description": "Counts how many resources belong to each series.",
        "roles": ALL_TIERS,
        "sql": """SELECT sr.Series_ID, sr.Title AS Series_Title, COUNT(po.Resource_ID) AS Total_Resources
FROM SERIES sr
JOIN PART_OF po ON sr.Series_ID = po.Series_ID
GROUP BY sr.Series_ID, sr.Title
ORDER BY Total_Resources DESC;""",
    },
    {
        "id": "publishers-resource-count",
        "category": "Catalog & Resources",
        "label": "Publishers by Resource Count",
        "description": "Counts how many resources each publisher has published.",
        "roles": ALL_TIERS,
        "sql": """SELECT p.Publisher_ID, p.Name AS Publisher_Name, COUNT(pub.Resource_ID) AS Total_Resources
FROM PUBLISHER p
JOIN PUBLISHES pub ON p.Publisher_ID = pub.Publisher_ID
GROUP BY p.Publisher_ID, p.Name
ORDER BY Total_Resources DESC;""",
    },

    # --- Reader Engagement (public rankings for all, per-user stats for staff/admin) ---
    {
        "id": "highest-rated",
        "category": "Reader Engagement & Reviews",
        "label": "Highest-Rated Resources",
        "description": "Lists resources with an average rating of 4 or higher and their review count.",
        "roles": ALL_TIERS,
        "sql": """SELECT r.Title, ROUND(AVG(rv.Rating), 2) AS Avg_Rating, COUNT(rv.Review_ID) AS Review_Count
FROM RESOURCE r
JOIN REVIEW rv ON r.Resource_ID = rv.Resource_ID
GROUP BY r.Resource_ID, r.Title
HAVING AVG(rv.Rating) >= 4
ORDER BY Avg_Rating DESC, Review_Count DESC;""",
    },
    {
        "id": "most-downloaded",
        "category": "Reader Engagement & Reviews",
        "label": "Most Downloaded Resources",
        "description": "Ranks the top 10 resources by total downloads.",
        "roles": ALL_TIERS,
        "sql": """SELECT r.Title, COUNT(d.Download_ID) AS Total_Downloads
FROM RESOURCE r
JOIN DOWNLOAD d ON r.Resource_ID = d.Resource_ID
GROUP BY r.Resource_ID, r.Title
ORDER BY Total_Downloads DESC
LIMIT 10;""",
    },
    {
        "id": "most-favorited",
        "category": "Reader Engagement & Reviews",
        "label": "Most Favorited Resources",
        "description": "Ranks the top 10 resources added to user favorites.",
        "roles": ALL_TIERS,
        "sql": """SELECT r.Title, COUNT(f.User_ID) AS Favorite_Count
FROM RESOURCE r
JOIN FAVORITES f ON r.Resource_ID = f.Resource_ID
GROUP BY r.Resource_ID, r.Title
ORDER BY Favorite_Count DESC
LIMIT 10;""",
    },
    {
        "id": "reading-lists-size",
        "category": "Reader Engagement & Reviews",
        "label": "Public Reading Lists",
        "description": "Shows reading lists, visibility, and total items inside.",
        "roles": ALL_TIERS,
        "sql": """SELECT rl.List_Name, rl.Visibility, COUNT(c.Resource_ID) AS Total_Items
FROM READING_LIST rl
JOIN CONTAINS c ON rl.List_ID = c.List_ID
GROUP BY rl.List_ID, rl.List_Name, rl.Visibility
ORDER BY Total_Items DESC;""",
    },
    {
        "id": "downloads-by-user",
        "category": "Reader Engagement & Reviews",
        "label": "Downloads Grouped by User",
        "description": "Counts total downloads per user.",
        "roles": STAFF_UP,
        "sql": """SELECT CONCAT(u.First_Name, ' ', u.Last_Name) AS Username, COUNT(d.Download_ID) AS Total_Downloads
FROM USER u
JOIN DOWNLOAD d ON u.User_ID = d.User_ID
GROUP BY u.User_ID, u.First_Name, u.Last_Name
ORDER BY Total_Downloads DESC;""",
    },
    {
        "id": "reading-sessions-by-user",
        "category": "Reader Engagement & Reviews",
        "label": "Reading Sessions by User",
        "description": "Counts total reading sessions per user.",
        "roles": STAFF_UP,
        "sql": """SELECT CONCAT(u.First_Name, ' ', u.Last_Name) AS Username, COUNT(rs.Session_ID) AS Total_Sessions
FROM USER u
JOIN READING_SESSION rs ON u.User_ID = rs.User_ID
GROUP BY u.User_ID, u.First_Name, u.Last_Name
ORDER BY Total_Sessions DESC;""",
    },
    {
        "id": "bookmarks-by-user",
        "category": "Reader Engagement & Reviews",
        "label": "Bookmarks Grouped by User",
        "description": "Counts total bookmarks saved per user.",
        "roles": STAFF_UP,
        "sql": """SELECT CONCAT(u.First_Name, ' ', u.Last_Name) AS Username, COUNT(b.Bookmark_ID) AS Total_Bookmarks
FROM USER u
JOIN BOOKMARK b ON u.User_ID = b.User_ID
GROUP BY u.User_ID, u.First_Name, u.Last_Name
ORDER BY Total_Bookmarks DESC;""",
    },
    {
        "id": "annotations-by-user",
        "category": "Reader Engagement & Reviews",
        "label": "Annotations Grouped by User",
        "description": "Counts total highlights and annotations created per user.",
        "roles": STAFF_UP,
        "sql": """SELECT CONCAT(u.First_Name, ' ', u.Last_Name) AS Username, COUNT(a.Annotation_ID) AS Total_Annotations
FROM USER u
JOIN ANNOTATION a ON u.User_ID = a.User_ID
GROUP BY u.User_ID, u.First_Name, u.Last_Name
ORDER BY Total_Annotations DESC;""",
    },
    {
        "id": "search-queries-by-user",
        "category": "Reader Engagement & Reviews",
        "label": "Search Queries by User",
        "description": "Counts total searches and average result count per user.",
        "roles": STAFF_UP,
        "sql": """SELECT u.User_ID, CONCAT(u.First_Name, ' ', u.Last_Name) AS Full_Name, COUNT(sq.Query_ID) AS Total_Searches, ROUND(AVG(sq.Result_Count), 2) AS Avg_Results
FROM USER u
JOIN SEARCH_QUERY sq ON u.User_ID = sq.User_ID
GROUP BY u.User_ID, u.First_Name, u.Last_Name
ORDER BY Total_Searches DESC;""",
    },
    {
        "id": "reading-goals-by-user",
        "category": "Reader Engagement & Reviews",
        "label": "Reading Goals by User",
        "description": "Totals reading goals, target pages, and target books per user.",
        "roles": STAFF_UP,
        "sql": """SELECT u.User_ID, CONCAT(u.First_Name, ' ', u.Last_Name) AS Full_Name, COUNT(rg.Goal_ID) AS Total_Goals, SUM(rg.Target_Pages) AS Total_Target_Pages, SUM(rg.Target_Books) AS Total_Target_Books
FROM USER u
JOIN READING_GOAL rg ON u.User_ID = rg.User_ID
GROUP BY u.User_ID, u.First_Name, u.Last_Name
ORDER BY Total_Goals DESC;""",
    },
    {
        "id": "top-users-achievements",
        "category": "Reader Engagement & Reviews",
        "label": "Top Users by Achievements",
        "description": "Finds users who have earned the most achievement badges.",
        "roles": STAFF_UP,
        "sql": """SELECT CONCAT(u.First_Name, ' ', u.Last_Name) AS User_Name, COUNT(e.Achievement_ID) AS Badges_Earned
FROM USER u
JOIN EARNS e ON u.User_ID = e.User_ID
GROUP BY u.User_ID, u.First_Name, u.Last_Name
ORDER BY Badges_Earned DESC
LIMIT 10;""",
    },

    # --- Users, Roles & Institutions ---
    {
        "id": "active-users-roles",
        "category": "Users, Roles & Institutions",
        "label": "Active Users & Roles",
        "description": "Lists all active user accounts with their full name, email, and role.",
        "roles": ADMIN_ONLY,
        "sql": """SELECT CONCAT(u.First_Name, ' ', u.Last_Name) AS User_Name, u.Email, ro.Role_Name
FROM USER u
JOIN ROLE ro ON u.Role_ID = ro.Role_ID
WHERE u.Account_Status = 'Active'
ORDER BY ro.Role_Name, User_Name;""",
    },
    {
        "id": "role-permissions",
        "category": "Users, Roles & Institutions",
        "label": "Role Permissions",
        "description": "Shows which permissions are granted to each role.",
        "roles": ADMIN_ONLY,
        "sql": """SELECT ro.Role_Name, p.Permission_Name
FROM ROLE ro
JOIN HAS_PERMISSION hp ON ro.Role_ID = hp.Role_ID
JOIN PERMISSION p ON hp.Permission_ID = p.Permission_ID
ORDER BY ro.Role_Name;""",
    },
    {
        "id": "notifications-by-user",
        "category": "Users, Roles & Institutions",
        "label": "Notifications by User",
        "description": "Counts total notifications sent to each user.",
        "roles": ADMIN_ONLY,
        "sql": """SELECT u.User_ID, CONCAT(u.First_Name, ' ', u.Last_Name) AS Full_Name, COUNT(n.Notification_ID) AS Total_Notifications
FROM USER u
JOIN NOTIFICATION n ON u.User_ID = n.User_ID
GROUP BY u.User_ID, u.First_Name, u.Last_Name
ORDER BY Total_Notifications DESC;""",
    },
    {
        "id": "institutions-by-country",
        "category": "Users, Roles & Institutions",
        "label": "Institutions by Country",
        "description": "Counts partner institutions grouped by country.",
        "roles": ALL_TIERS,
        "sql": """SELECT c.Country, COUNT(i.Institution_ID) AS Institution_Count
FROM INSTITUTION i
JOIN CITY c ON i.City = c.City
GROUP BY c.Country
HAVING COUNT(i.Institution_ID) >= 1
ORDER BY Institution_Count DESC;""",
    },

    # --- Loans, Requests & Holds (Staff/Security/Admin) ---
    {
        "id": "active-loans",
        "category": "Loans, Requests & Holds",
        "label": "Active Loans (Not Returned)",
        "description": "Displays currently borrowed resources that have no return date yet.",
        "roles": STAFF_UP,
        "sql": """SELECT CONCAT(u.First_Name, ' ', u.Last_Name) AS Borrower, r.Title, l.Issue_Date, l.Due_Date
FROM LOAN l
JOIN USER u ON l.User_ID = u.User_ID
JOIN RESOURCE r ON l.Resource_ID = r.Resource_ID
WHERE l.Return_Date IS NULL
ORDER BY l.Due_Date;""",
    },
    {
        "id": "top-15-loans-users",
        "category": "Loans, Requests & Holds",
        "label": "Top 15 Users by Loans",
        "description": "Ranks the top 15 users with the most loans.",
        "roles": STAFF_UP,
        "sql": """SELECT u.User_ID, CONCAT(u.First_Name, ' ', u.Last_Name) AS Full_Name, COUNT(l.Loan_ID) AS Total_Loans
FROM USER u
JOIN LOAN l ON u.User_ID = l.User_ID
GROUP BY u.User_ID, u.First_Name, u.Last_Name
ORDER BY Total_Loans DESC
LIMIT 15;""",
    },
    {
        "id": "resources-most-loans",
        "category": "Loans, Requests & Holds",
        "label": "Resources with Most Loans",
        "description": "Counts total loans for each resource.",
        "roles": STAFF_SEC_ADMIN,
        "sql": """SELECT r.Resource_ID, r.Title, COUNT(l.Loan_ID) AS Total_Loans
FROM RESOURCE r
JOIN LOAN l ON r.Resource_ID = l.Resource_ID
GROUP BY r.Resource_ID, r.Title
ORDER BY Total_Loans DESC;""",
    },
    {
        "id": "resource-files-most-loans",
        "category": "Loans, Requests & Holds",
        "label": "Resource Files with Most Loans",
        "description": "Counts loans linked to each resource file's parent resource.",
        "roles": STAFF_UP,
        "sql": """SELECT rf.Resource_ID, rf.File_No, r.Title, COUNT(l.Loan_ID) AS Total_Loans
FROM RESOURCE_FILE rf
JOIN RESOURCE r ON rf.Resource_ID = r.Resource_ID
JOIN LOAN l ON rf.Resource_ID = l.Resource_ID
GROUP BY rf.Resource_ID, rf.File_No, r.Title
ORDER BY Total_Loans DESC;""",
    },
    {
        "id": "holds-by-user",
        "category": "Loans, Requests & Holds",
        "label": "Holds by User",
        "description": "Counts total holds placed by each user.",
        "roles": STAFF_UP,
        "sql": """SELECT u.User_ID, CONCAT(u.First_Name, ' ', u.Last_Name) AS Full_Name, COUNT(h.Hold_ID) AS Total_Holds
FROM USER u
JOIN HOLD h ON u.User_ID = h.User_ID
GROUP BY u.User_ID, u.First_Name, u.Last_Name
ORDER BY Total_Holds DESC;""",
    },
    {
        "id": "pending-requests",
        "category": "Loans, Requests & Holds",
        "label": "Pending Resource Requests",
        "description": "Lists user-requested resources still waiting for a decision.",
        "roles": STAFF_UP,
        "sql": """SELECT CONCAT(u.First_Name, ' ', u.Last_Name) AS Requested_By, rr.Requested_Title, rr.Requested_Author, rr.Requested_At
FROM RESOURCE_REQUEST rr
JOIN USER u ON rr.User_ID = u.User_ID
WHERE rr.Request_Status = 'Pending'
ORDER BY rr.Requested_At;""",
    },

    # --- Subscriptions, Billing & Licensing (Staff/Admin) ---
    {
        "id": "revenue-by-method",
        "category": "Subscriptions, Billing & Licensing",
        "label": "Revenue by Payment Method",
        "description": "Totals paid revenue and payment count grouped by payment method.",
        "roles": STAFF_UP,
        "sql": """SELECT Method, COUNT(Payment_ID) AS Payment_Count, SUM(Amount) AS Total_Revenue
FROM PAYMENT
WHERE Payment_Status = 'Paid'
GROUP BY Method
ORDER BY Total_Revenue DESC;""",
    },
    {
        "id": "plan-revenue",
        "category": "Subscriptions, Billing & Licensing",
        "label": "Subscription Plan Revenue",
        "description": "Shows subscriber count and total agreed price per subscription plan.",
        "roles": STAFF_UP,
        "sql": """SELECT sp.Plan_Name, COUNT(s.Subscription_ID) AS Subscribers, SUM(s.Agreed_Price) AS Total_Value
FROM SUBSCRIPTION_PLAN sp
JOIN SUBSCRIPTION s ON sp.Plan_ID = s.Plan_ID
GROUP BY sp.Plan_ID, sp.Plan_Name
ORDER BY Total_Value DESC;""",
    },
    {
        "id": "plan-highest-promo",
        "category": "Subscriptions, Billing & Licensing",
        "label": "Plans with Highest Promo Discount",
        "description": "Finds the maximum promo code discount available per subscription plan.",
        "roles": ALL_TIERS,
        "sql": """SELECT sp.Plan_ID, sp.Plan_Name, MAX(pc.Discount_Percent) AS Highest_Discount
FROM SUBSCRIPTION_PLAN sp
JOIN APPLIES_TO ap ON sp.Plan_ID = ap.Plan_ID
JOIN PROMO_CODE pc ON ap.Promo_ID = pc.Promo_ID
GROUP BY sp.Plan_ID, sp.Plan_Name
ORDER BY Highest_Discount DESC;""",
    },
    {
        "id": "subscriptions-by-user",
        "category": "Subscriptions, Billing & Licensing",
        "label": "Subscriptions by User",
        "description": "Totals subscription count and agreed price per user.",
        "roles": ADMIN_ONLY,
        "sql": """SELECT u.User_ID, CONCAT(u.First_Name, ' ', u.Last_Name) AS Full_Name, COUNT(s.Subscription_ID) AS Total_Subscriptions, SUM(s.Agreed_Price) AS Total_Subscription_Value
FROM USER u
JOIN HOLDS h ON u.User_ID = h.User_ID
JOIN SUBSCRIPTION s ON h.Subscription_ID = s.Subscription_ID
GROUP BY u.User_ID, u.First_Name, u.Last_Name
ORDER BY Total_Subscriptions DESC, Total_Subscription_Value DESC;""",
    },
    {
        "id": "invoices-by-user",
        "category": "Subscriptions, Billing & Licensing",
        "label": "Invoices by User",
        "description": "Totals invoice count, billed amount, and highest invoice per user.",
        "roles": ADMIN_ONLY,
        "sql": """SELECT u.User_ID, CONCAT(u.First_Name, ' ', u.Last_Name) AS Full_Name, COUNT(i.Invoice_ID) AS Total_Invoices, SUM(i.Total_Amount) AS Total_Billed, MAX(i.Total_Amount) AS Highest_Invoice
FROM USER u
JOIN HOLDS h ON u.User_ID = h.User_ID
JOIN SUBSCRIPTION s ON h.Subscription_ID = s.Subscription_ID
JOIN INVOICE i ON s.Subscription_ID = i.Subscription_ID
GROUP BY u.User_ID, u.First_Name, u.Last_Name
ORDER BY Total_Billed DESC;""",
    },
    {
        "id": "payments-by-user",
        "category": "Subscriptions, Billing & Licensing",
        "label": "Payments by User",
        "description": "Totals payment count, amount paid, and average payment per user.",
        "roles": ADMIN_ONLY,
        "sql": """SELECT u.User_ID, CONCAT(u.First_Name, ' ', u.Last_Name) AS Full_Name, COUNT(p.Payment_ID) AS Total_Payments, SUM(p.Amount) AS Total_Paid, ROUND(AVG(p.Amount), 2) AS Avg_Payment
FROM USER u
JOIN HOLDS h ON u.User_ID = h.User_ID
JOIN SUBSCRIPTION s ON h.Subscription_ID = s.Subscription_ID
JOIN INVOICE i ON s.Subscription_ID = i.Subscription_ID
JOIN PAYMENT p ON i.Invoice_ID = p.Invoice_ID
GROUP BY u.User_ID, u.First_Name, u.Last_Name
ORDER BY Total_Paid DESC;""",
    },
    {
        "id": "users-most-refunds",
        "category": "Subscriptions, Billing & Licensing",
        "label": "Users with Most Refunds",
        "description": "Counts refunds and sums refunded amounts per user.",
        "roles": ADMIN_ONLY,
        "sql": """SELECT u.User_ID, CONCAT(u.First_Name, ' ', u.Last_Name) AS Full_Name, COUNT(rf.Refund_ID) AS Total_Refunds, SUM(rf.Refund_Amount) AS Total_Refund_Amount
FROM USER u
JOIN HOLDS h ON u.User_ID = h.User_ID
JOIN SUBSCRIPTION s ON h.Subscription_ID = s.Subscription_ID
JOIN INVOICE i ON s.Subscription_ID = i.Subscription_ID
JOIN PAYMENT p ON i.Invoice_ID = p.Invoice_ID
JOIN REFUND rf ON p.Payment_ID = rf.Payment_ID
GROUP BY u.User_ID, u.First_Name, u.Last_Name
ORDER BY Total_Refunds DESC, Total_Refund_Amount DESC;""",
    },
    {
        "id": "refund-summary",
        "category": "Subscriptions, Billing & Licensing",
        "label": "Refund Summary by Status",
        "description": "Totals refund counts and amounts grouped by refund status.",
        "roles": STAFF_UP,
        "sql": """SELECT Refund_Status, COUNT(Refund_ID) AS Refund_Count, SUM(Refund_Amount) AS Total_Refunded
FROM REFUND
GROUP BY Refund_Status;""",
    },
    {
        "id": "license-most-users",
        "category": "Subscriptions, Billing & Licensing",
        "label": "License with Most Users",
        "description": "Counts distinct users borrowing under each license.",
        "roles": STAFF_UP,
        "sql": """SELECT li.License_ID, li.License_Name, COUNT(DISTINCT l.User_ID) AS Total_Users
FROM LICENSE li
JOIN LICENSE_AGREEMENT la ON li.License_ID = la.License_ID
JOIN LOAN l ON la.Agreement_ID = l.Agreement_ID
GROUP BY li.License_ID, li.License_Name
ORDER BY Total_Users DESC;""",
    },
    {
        "id": "license-agreements-summary",
        "category": "Subscriptions, Billing & Licensing",
        "label": "License Agreements Summary",
        "description": "Counts covered resources and loans per license agreement.",
        "roles": STAFF_UP,
        "sql": """SELECT la.Agreement_ID, la.Agreement_Status, COUNT(DISTINCT c.Resource_ID) AS Total_Resources, COUNT(DISTINCT l.Loan_ID) AS Total_Loans
FROM LICENSE_AGREEMENT la
LEFT JOIN COVERS c ON la.Agreement_ID = c.Agreement_ID
LEFT JOIN LOAN l ON la.Agreement_ID = l.Agreement_ID
GROUP BY la.Agreement_ID, la.Agreement_Status
ORDER BY Total_Loans DESC;""",
    },

    # --- Preservation, Storage & Rights (Staff/Security/Admin) ---
    {
        "id": "open-takedowns",
        "category": "Preservation, Storage & Rights",
        "label": "Open Takedown Requests",
        "description": "Lists unresolved copyright takedown requests with claimant info.",
        "roles": STAFF_SEC_ADMIN,
        "sql": """SELECT r.Title, cl.Claimant_Name, t.Claimant_Email, t.Reason, t.Requested_At
FROM TAKEDOWN_REQUEST t
JOIN RESOURCE r ON t.Resource_ID = r.Resource_ID
JOIN CLAIMANT cl ON t.Claimant_Email = cl.Claimant_Email
WHERE t.Request_Status = 'Open'
ORDER BY t.Requested_At;""",
    },
    {
        "id": "copies-by-region",
        "category": "Preservation, Storage & Rights",
        "label": "Preservation Copies by Region",
        "description": "Counts stored resource copies grouped by region and storage type.",
        "roles": STAFF_SEC_ADMIN,
        "sql": """SELECT sl.Region, sl.Storage_Type, COUNT(rc.Copy_ID) AS Copy_Count
FROM RESOURCE_COPY rc
JOIN STORAGE_LOCATION sl ON rc.Location_ID = sl.Location_ID
GROUP BY sl.Region, sl.Storage_Type
ORDER BY Copy_Count DESC;""",
    },
    {
        "id": "storage-by-format",
        "category": "Preservation, Storage & Rights",
        "label": "Storage Usage by File Format",
        "description": "Shows file count and total bytes stored per format.",
        "roles": STAFF_SEC_ADMIN,
        "sql": """SELECT ff.Format_Name, COUNT(rf.Resource_ID) AS File_Count, SUM(rf.File_Size) AS Total_Bytes
FROM FILE_FORMAT ff
JOIN RESOURCE_FILE rf ON ff.Format_ID = rf.Format_ID
GROUP BY ff.Format_ID, ff.Format_Name
ORDER BY Total_Bytes DESC;""",
    },

    # --- Security & Incident Response (Security/Admin only) ---
    {
        "id": "open-incidents-severity",
        "category": "Security & Incident Response",
        "label": "Open Incidents by Severity",
        "description": "Totals open security incidents and estimated impact per severity.",
        "roles": SEC_ADMIN,
        "sql": """SELECT Severity, COUNT(Incident_ID) AS Incident_Count, SUM(Estimated_Impact_USD) AS Total_Impact
FROM INCIDENT
WHERE Status = 'Open'
GROUP BY Severity
ORDER BY Total_Impact DESC;""",
    },
    {
        "id": "unpatched-vulns",
        "category": "Security & Incident Response",
        "label": "Unpatched High/Critical CVEs",
        "description": "Finds High and Critical vulnerabilities without an available patch.",
        "roles": SEC_ADMIN,
        "sql": """SELECT v.CVE_Code, v.Title, v.CVSS_Score, cr.Severity
FROM VULNERABILITY v
JOIN CVSS_RATING cr ON v.CVSS_Score = cr.CVSS_Score
WHERE v.Patch_Available = 0 AND cr.Severity IN ('High', 'Critical')
ORDER BY v.CVSS_Score DESC;""",
    },
    {
        "id": "analyst-workload",
        "category": "Security & Incident Response",
        "label": "Analyst Workload (Hours)",
        "description": "Calculates total investigation hours logged by each analyst.",
        "roles": SEC_ADMIN,
        "sql": """SELECT CONCAT(u.First_Name, ' ', u.Last_Name) AS Analyst_Name, a.Analyst_Tier, SUM(inv.Hours_Spent) AS Total_Hours
FROM ANALYST a
JOIN USER u ON a.User_ID = u.User_ID
JOIN INVESTIGATION inv ON a.Analyst_ID = inv.Analyst_ID
GROUP BY a.Analyst_ID, u.First_Name, u.Last_Name, a.Analyst_Tier
ORDER BY Total_Hours DESC;""",
    },
]

QUERY_MAP = {q["id"]: q for q in QUERIES}


@app.route("/login", methods=["GET"])
def login_page():
    if current_user():
        return redirect(url_for("index"))
    return render_template("login.html", login_sql=LOGIN_SQL_TEMPLATE)


@app.route("/api/login", methods=["POST"])
def api_login():
    data = request.get_json(silent=True) or {}
    email = (data.get("email") or "").strip().lower()
    password = data.get("password") or ""

    if not email or not password:
        return jsonify({"error": "Email and password are required.", "sql": LOGIN_SQL_TEMPLATE}), 400

    try:
        _, rows = run_select(LOGIN_SQL_TEMPLATE, (email, password))
    except Exception as exc:
        return jsonify({"error": f"Database error: {exc}"}), 500

    if not rows:
        return jsonify({"error": "Invalid email or password.", "sql": LOGIN_SQL_TEMPLATE}), 401

    user = rows[0]
    if user["Account_Status"] != "Active":
        return jsonify({
            "error": f"Account is {user['Account_Status']}. Contact an administrator.",
            "sql": LOGIN_SQL_TEMPLATE,
        }), 403

    tier = ROLE_TIERS.get(user["Role_Name"], "USER")
    session["user"] = {
        "user_id": user["User_ID"],
        "full_name": f"{user['First_Name']} {user['Last_Name']}",
        "email": user["Email"],
        "role_id": user["Role_ID"],
        "role_name": user["Role_Name"],
        "tier": tier,
    }
    return jsonify({"ok": True, "user": session["user"], "sql": LOGIN_SQL_TEMPLATE})


@app.route("/api/logout", methods=["POST"])
def api_logout():
    session.clear()
    return jsonify({"ok": True})


@app.route("/")
@login_required
def index():
    return render_template("index.html")


@app.route("/api/meta")
@login_required
def meta():
    user = current_user()
    tier = user["tier"]
    try:
        _, tbls = run_select(
            "SELECT table_name FROM information_schema.tables "
            "WHERE table_schema = %s ORDER BY table_name;",
            (DB_CONFIG["database"],),
        )
        all_tables = [r["table_name"] for r in tbls]
        visible_tables = [t for t in all_tables if can_browse_table(tier, t)]

        allowed_queries = [q for q in QUERIES if tier in q["roles"]]
        categories = {}
        for q in allowed_queries:
            categories.setdefault(q["category"], []).append({
                "id": q["id"],
                "label": q["label"],
                "description": q["description"],
                "sql": q["sql"],
                "roles": q["roles"],
                "user_scoped": bool(q.get("user_scoped")),
            })

        return jsonify({
            "user": user,
            "database": DB_CONFIG["database"],
            "host": f"{DB_CONFIG['host']}:{DB_CONFIG['port']}",
            "total_tables": len(all_tables),
            "table_count": len(visible_tables),
            "query_count": len(allowed_queries),
            "total_queries": len(QUERIES),
            "tables": visible_tables,
            "categories": categories,
            "login_sql": LOGIN_SQL_TEMPLATE,
        })
    except Exception as exc:
        return jsonify({"error": str(exc)}), 500


@app.route("/api/query/<query_id>")
@login_required
def run_preset_query(query_id):
    user = current_user()
    q = QUERY_MAP.get(query_id)
    if not q:
        return jsonify({"error": "Unknown report query"}), 404
    if user["tier"] not in q["roles"]:
        return jsonify({"error": f"Access denied for role '{user['role_name']}' ({user['tier']})."}), 403
    try:
        params = (user["user_id"],) if q.get("user_scoped") else None
        cols, rows = run_select(q["sql"], params)
        display_sql = q["sql"]
        if params:
            display_sql = q["sql"].replace("%s", str(user["user_id"]))
        return jsonify({
            "id": q["id"],
            "category": q["category"],
            "label": q["label"],
            "description": q["description"],
            "sql": display_sql,
            "columns": cols,
            "rows": rows,
            "row_count": len(rows),
            "executed_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "executed_by": f"{user['full_name']} ({user['role_name']})",
            "tier": user["tier"],
        })
    except Exception as exc:
        return jsonify({"error": str(exc)}), 500


@app.route("/api/query/<query_id>/csv")
@login_required
def export_query_csv(query_id):
    user = current_user()
    q = QUERY_MAP.get(query_id)
    if not q:
        return jsonify({"error": "Unknown report query"}), 404
    if user["tier"] not in q["roles"]:
        return jsonify({"error": "Access denied"}), 403
    params = (user["user_id"],) if q.get("user_scoped") else None
    cols, rows = run_select(q["sql"], params)
    buf = io.StringIO()
    writer = csv.writer(buf)
    writer.writerow(cols)
    for r in rows:
        writer.writerow(["" if r[c] is None else r[c] for c in cols])
    return Response(
        buf.getvalue(),
        mimetype="text/csv",
        headers={"Content-Disposition": f'attachment; filename="{query_id}_report.csv"'},
    )


@app.route("/api/table/<table_name>")
@login_required
def browse_table(table_name):
    user = current_user()
    tier = user["tier"]
    if tier == "USER":
        return jsonify({"error": "Table browser is restricted to Staff, Security, and Admin roles."}), 403
    try:
        _, tbls = run_select(
            "SELECT table_name FROM information_schema.tables WHERE table_schema = %s;",
            (DB_CONFIG["database"],),
        )
        valid_tables = {r["table_name"] for r in tbls}
        if table_name not in valid_tables:
            return jsonify({"error": "Table not found"}), 404
        if not can_browse_table(tier, table_name):
            return jsonify({"error": f"Access denied to table `{table_name}` for {tier} role."}), 403
        limit = min(max(int(request.args.get("limit", 50)), 1), 200)
        sql = f"SELECT * FROM `{table_name}` LIMIT {limit};"
        cols, rows = run_select(sql)
        # Never expose raw password hashes in the UI table browser
        if "Password_Hash" in cols:
            for r in rows:
                r["Password_Hash"] = "•••••••• (SHA-256 hidden)"
        return jsonify({
            "id": None,
            "category": "Table Browser",
            "label": f"Table Report: {table_name}",
            "description": f"Showing up to {limit} rows from `{table_name}`.",
            "sql": sql,
            "columns": cols,
            "rows": rows,
            "row_count": len(rows),
            "executed_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "executed_by": f"{user['full_name']} ({user['role_name']})",
            "tier": tier,
        })
    except Exception as exc:
        return jsonify({"error": str(exc)}), 500


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=False)
