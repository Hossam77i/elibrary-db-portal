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
    "USER", "ROLE", "PERMISSION", "Role_Permission", "USER_PHONE",
    "USER_NOTIFICATION_PREFERENCE", "ACTIVITY_LOG",
}
BILLING_TABLES = {
    "PAYMENT", "INVOICE", "REFUND", "SUBSCRIPTION", "SUBSCRIPTION_PLAN",
    "PLAN_TYPE", "PROMO_CODE", "Promo_Plan", "HOLDS", "PURCHASES", "REDEEMS",
    "ACQUISITION", "SOURCE", "LICENSE_AGREEMENT", "RIGHTS_HOLDER",
}
SECURITY_TABLES = {
    "ANALYST", "INVESTIGATION", "EVIDENCE", "INCIDENT",
    "VULNERABILITY", "CVSS_RATING", "DEVICE_VULNERABILITY", "Incident_Vulnerability",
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
        return table_name not in BILLING_TABLES and table_name not in {"USER", "ROLE", "PERMISSION", "Role_Permission"}
    if tier == "STAFF":
        return table_name not in SECURITY_TABLES and table_name not in SENSITIVE_USER_TABLES
    return False


# Personal (logged-in user) queries + 47 preset system queries with explicit RBAC tiers.
# Any query with user_scoped=True passes (user["user_id"],) as the SQL parameter.
QUERIES = [
    {
        "id": 'my-profile',
        "category": 'My Account',
        "label": 'My Profile & Role',
        "description": 'Displays your account profile, role, institution, phones, and assigned permissions.',
        "roles": ALL_TIERS,
        "user_scoped": True,
        "sql": """SELECT u.User_ID, CONCAT(u.First_Name, ' ', u.Last_Name) AS Full_Name,
       u.Email, u.Registration_Date, u.Account_Status, r.Role_Name,
       GROUP_CONCAT(DISTINCT p.Permission_Name ORDER BY p.Permission_Name SEPARATOR ', ') AS Permissions
FROM USER u
JOIN ROLE r ON u.Role_ID = r.Role_ID
LEFT JOIN Role_Permission hp ON r.Role_ID = hp.Role_ID
LEFT JOIN PERMISSION p ON hp.Permission_ID = p.Permission_ID
WHERE u.User_ID = %s
GROUP BY u.User_ID, u.First_Name, u.Last_Name, u.Email, u.Registration_Date, u.Account_Status, r.Role_Name;""",
    },
    {
        "id": 'my-loans',
        "category": 'My Account',
        "label": 'My Loans',
        "description": 'Shows resources you borrowed with agreement status, access level, and categories.',
        "roles": ALL_TIERS,
        "user_scoped": True,
        "sql": """SELECT l.Loan_ID, CONCAT(u.First_Name, ' ', u.Last_Name) AS Borrower,
       r.Title, r.Resource_Type, l.Issue_Date, l.Due_Date, l.Return_Date, l.Loan_Status,
       la.Agreement_Status,
       GROUP_CONCAT(DISTINCT cat.Category_Name ORDER BY cat.Category_Name SEPARATOR ', ') AS Categories
FROM LOAN l
JOIN USER u ON l.User_ID = u.User_ID
JOIN RESOURCE r ON l.Resource_ID = r.Resource_ID
LEFT JOIN LICENSE_AGREEMENT la ON l.Agreement_ID = la.Agreement_ID
LEFT JOIN Resource_Category b ON r.Resource_ID = b.Resource_ID
LEFT JOIN CATEGORY cat ON b.Category_ID = cat.Category_ID
WHERE l.User_ID = %s
GROUP BY l.Loan_ID, u.First_Name, u.Last_Name, r.Title, r.Resource_Type,
         l.Issue_Date, l.Due_Date, l.Return_Date, l.Loan_Status, la.Agreement_Status
ORDER BY l.Issue_Date DESC;""",
    },
    {
        "id": 'my-holds',
        "category": 'My Account',
        "label": 'My Holds',
        "description": 'Shows holds placed under your account with resource status, access level, and languages.',
        "roles": ALL_TIERS,
        "user_scoped": True,
        "sql": """SELECT h.Hold_ID, CONCAT(u.First_Name, ' ', u.Last_Name) AS Full_Name,
       r.Title, r.Status AS Resource_Status, h.Placed_At, h.Expires_At, h.Hold_Status,
       al.Level_Name,
       GROUP_CONCAT(DISTINCT lg.Language_Name ORDER BY lg.Language_Name SEPARATOR ', ') AS Languages
FROM HOLD h
JOIN USER u ON h.User_ID = u.User_ID
JOIN RESOURCE r ON h.Resource_ID = r.Resource_ID
LEFT JOIN ACCESS_LEVEL al ON r.Level_ID = al.Level_ID
LEFT JOIN Resource_Language il ON r.Resource_ID = il.Resource_ID
LEFT JOIN LANGUAGE lg ON il.Language_Code = lg.Language_Code
WHERE h.User_ID = %s
GROUP BY h.Hold_ID, u.First_Name, u.Last_Name, r.Title, r.Status,
         h.Placed_At, h.Expires_At, h.Hold_Status, al.Level_Name
ORDER BY h.Placed_At DESC;""",
    },
    {
        "id": 'my-downloads',
        "category": 'My Account',
        "label": 'My Downloads',
        "description": 'Lists resources you downloaded with file format, size, and subscription plan used.',
        "roles": ALL_TIERS,
        "user_scoped": True,
        "sql": """SELECT d.Download_ID, CONCAT(u.First_Name, ' ', u.Last_Name) AS Full_Name,
       r.Title, d.File_No, ff.Format_Name, rf.File_Size, d.Downloaded_At,
       sp.Plan_Name,
       GROUP_CONCAT(DISTINCT t.Tag_Name ORDER BY t.Tag_Name SEPARATOR ', ') AS Tags
FROM DOWNLOAD d
JOIN USER u ON d.User_ID = u.User_ID
JOIN RESOURCE_FILE rf ON d.Resource_ID = rf.Resource_ID AND d.File_No = rf.File_No
JOIN RESOURCE r ON rf.Resource_ID = r.Resource_ID
LEFT JOIN FILE_FORMAT ff ON rf.Format_ID = ff.Format_ID
LEFT JOIN USES_SUBSCRIPTION us ON d.Download_ID = us.Download_ID
LEFT JOIN SUBSCRIPTION s ON us.Subscription_ID = s.Subscription_ID
LEFT JOIN SUBSCRIPTION_PLAN sp ON s.Plan_ID = sp.Plan_ID
LEFT JOIN Resource_Tag tw ON r.Resource_ID = tw.Resource_ID
LEFT JOIN TAG t ON tw.Tag_ID = t.Tag_ID
WHERE d.User_ID = %s
GROUP BY d.Download_ID, u.First_Name, u.Last_Name, r.Title, d.File_No,
         ff.Format_Name, rf.File_Size, d.Downloaded_At, sp.Plan_Name
ORDER BY d.Downloaded_At DESC;""",
    },
    {
        "id": 'my-bookmarks',
        "category": 'My Account',
        "label": 'My Bookmarks',
        "description": 'Lists bookmarks saved under your account with file format, resource title, and chapters.',
        "roles": ALL_TIERS,
        "user_scoped": True,
        "sql": """SELECT b.Bookmark_ID, CONCAT(u.First_Name, ' ', u.Last_Name) AS Full_Name,
       r.Title, ff.Format_Name, b.Label, b.Position_Type, b.Position_Value, b.Created_At,
       GROUP_CONCAT(DISTINCT ch.Chapter_Title ORDER BY ch.Chapter_No SEPARATOR ', ') AS Chapters
FROM BOOKMARK b
JOIN USER u ON b.User_ID = u.User_ID
JOIN RESOURCE_FILE rf ON b.Resource_ID = rf.Resource_ID AND b.File_No = rf.File_No
JOIN RESOURCE r ON rf.Resource_ID = r.Resource_ID
LEFT JOIN FILE_FORMAT ff ON rf.Format_ID = ff.Format_ID
LEFT JOIN CHAPTER ch ON r.Resource_ID = ch.Resource_ID
WHERE b.User_ID = %s
GROUP BY b.Bookmark_ID, u.First_Name, u.Last_Name, r.Title, ff.Format_Name,
         b.Label, b.Position_Type, b.Position_Value, b.Created_At
ORDER BY b.Created_At DESC;""",
    },
    {
        "id": 'my-notifications',
        "category": 'My Account',
        "label": 'My Notifications',
        "description": 'Shows notifications sent to you along with your role and enabled notification channels.',
        "roles": ALL_TIERS,
        "user_scoped": True,
        "sql": """SELECT n.Notification_ID, CONCAT(u.First_Name, ' ', u.Last_Name) AS Full_Name,
       u.Email, r.Role_Name, n.Type, n.Message, n.Created_At, n.Read_At,
       GROUP_CONCAT(DISTINCT CONCAT(np.Notification_Type, ':', np.Channel)
                    ORDER BY np.Notification_Type SEPARATOR ', ') AS Enabled_Channels
FROM NOTIFICATION n
JOIN USER u ON n.User_ID = u.User_ID
JOIN ROLE r ON u.Role_ID = r.Role_ID
LEFT JOIN USER_NOTIFICATION_PREFERENCE np ON u.User_ID = np.User_ID AND np.Is_Enabled = 1
WHERE n.User_ID = %s
GROUP BY n.Notification_ID, u.First_Name, u.Last_Name, u.Email,
         r.Role_Name, n.Type, n.Message, n.Created_At, n.Read_At
ORDER BY n.Created_At DESC;""",
    },
    {
        "id": 'my-subscriptions',
        "category": 'My Account',
        "label": 'My Subscriptions & Invoices',
        "description": 'Shows your subscriptions, plan details, invoices, payments, and redeemed promos.',
        "roles": ALL_TIERS,
        "user_scoped": True,
        "sql": """SELECT s.Subscription_ID, CONCAT(u.First_Name, ' ', u.Last_Name) AS Full_Name,
       sp.Plan_Name, pt.Max_Seats, s.Start_Date, s.End_Date, s.Agreed_Price,
       i.Invoice_Number, i.Total_Amount, i.Due_Date,
       GROUP_CONCAT(DISTINCT pc.Code ORDER BY pc.Code SEPARATOR ', ') AS Promo_Codes,
       COUNT(DISTINCT p.Payment_ID) AS Payment_Count
FROM HOLDS h
JOIN USER u ON h.User_ID = u.User_ID
JOIN SUBSCRIPTION s ON h.Subscription_ID = s.Subscription_ID
JOIN SUBSCRIPTION_PLAN sp ON s.Plan_ID = sp.Plan_ID
LEFT JOIN PLAN_TYPE pt ON sp.Plan_Type = pt.Plan_Type
LEFT JOIN INVOICE i ON s.Subscription_ID = i.Subscription_ID
LEFT JOIN PAYMENT p ON i.Invoice_ID = p.Invoice_ID
LEFT JOIN REDEEMS rd ON s.Subscription_ID = rd.Subscription_ID
LEFT JOIN PROMO_CODE pc ON rd.Promo_ID = pc.Promo_ID
WHERE h.User_ID = %s
GROUP BY s.Subscription_ID, u.First_Name, u.Last_Name, sp.Plan_Name, pt.Max_Seats,
         s.Start_Date, s.End_Date, s.Agreed_Price, i.Invoice_Number, i.Total_Amount, i.Due_Date
ORDER BY s.Start_Date DESC;""",
    },
    {
        "id": 'top-resources-authors',
        "category": 'Catalog & Resources',
        "label": 'Top Resources with Most Authors',
        "description": 'Top 10 resources ranked by author count with full author list, publisher, and category.',
        "roles": ALL_TIERS,
        "sql": """SELECT r.Resource_ID, r.Title, r.Resource_Type, p.Name AS Publisher,
       COUNT(DISTINCT c.Author_ID) AS Author_Count,
       GROUP_CONCAT(DISTINCT CONCAT(a.First_Name, ' ', a.Last_Name)
                    ORDER BY c.Author_Order SEPARATOR ', ') AS Authors
FROM RESOURCE r
JOIN Resource_Author c ON r.Resource_ID = c.Resource_ID
JOIN AUTHOR a ON c.Author_ID = a.Author_ID
LEFT JOIN PUBLISHES pub ON r.Resource_ID = pub.Resource_ID
LEFT JOIN PUBLISHER p ON pub.Publisher_ID = p.Publisher_ID
GROUP BY r.Resource_ID, r.Title, r.Resource_Type, p.Name
ORDER BY Author_Count DESC, r.Title
LIMIT 10;""",
    },
    {
        "id": 'authors-list',
        "category": 'Catalog & Resources',
        "label": 'Authors List (Full Name)',
        "description": 'Unique authors with full name, nationality, resource count, and contributed titles.',
        "roles": ALL_TIERS,
        "sql": """SELECT DISTINCT a.Author_ID, CONCAT(a.First_Name, ' ', a.Last_Name) AS Full_Name,
       a.Nationality, COUNT(DISTINCT c.Resource_ID) AS Resource_Count,
       GROUP_CONCAT(DISTINCT r.Title ORDER BY r.Title SEPARATOR ', ') AS Titles
FROM AUTHOR a
LEFT JOIN Resource_Author c ON a.Author_ID = c.Author_ID
LEFT JOIN RESOURCE r ON c.Resource_ID = r.Resource_ID
GROUP BY a.Author_ID, a.First_Name, a.Last_Name, a.Nationality
ORDER BY Full_Name;""",
    },
    {
        "id": 'authors-resource-count',
        "category": 'Catalog & Resources',
        "label": 'Authors by Resource Count',
        "description": 'Counts contributed resources per author with roles, titles, and languages.',
        "roles": ALL_TIERS,
        "sql": """SELECT a.Author_ID, CONCAT(a.First_Name, ' ', a.Last_Name) AS Author_Name,
       a.Nationality, COUNT(DISTINCT c.Resource_ID) AS Total_Resources,
       GROUP_CONCAT(DISTINCT racr.Contribution_Role ORDER BY racr.Contribution_Role SEPARATOR ', ') AS Roles,
       GROUP_CONCAT(DISTINCT r.Title ORDER BY r.Title SEPARATOR ', ') AS Titles
FROM AUTHOR a
JOIN Resource_Author c ON a.Author_ID = c.Author_ID
LEFT JOIN Resource_Author_Contribution_Role racr ON c.Resource_ID = racr.Resource_ID AND c.Author_ID = racr.Author_ID
JOIN RESOURCE r ON c.Resource_ID = r.Resource_ID
GROUP BY a.Author_ID, a.First_Name, a.Last_Name, a.Nationality
ORDER BY Total_Resources DESC, Author_Name;""",
    },
    {
        "id": 'resources-publishers-categories',
        "category": 'Catalog & Resources',
        "label": 'Resources, Publishers & Categories',
        "description": 'Displays each resource with publisher, country, categories, languages, and tags.',
        "roles": ALL_TIERS,
        "sql": """SELECT r.Resource_ID, r.Title, r.Publication_Year, p.Name AS Publisher, ctry.Country,
       GROUP_CONCAT(DISTINCT cat.Category_Name ORDER BY cat.Category_Name SEPARATOR ', ') AS Categories,
       GROUP_CONCAT(DISTINCT lg.Language_Name ORDER BY lg.Language_Name SEPARATOR ', ') AS Languages,
       GROUP_CONCAT(DISTINCT t.Tag_Name ORDER BY t.Tag_Name SEPARATOR ', ') AS Tags
FROM RESOURCE r
LEFT JOIN PUBLISHES pub ON r.Resource_ID = pub.Resource_ID
LEFT JOIN PUBLISHER p ON pub.Publisher_ID = p.Publisher_ID
LEFT JOIN CITY ctry ON p.City = ctry.City
LEFT JOIN Resource_Category b ON r.Resource_ID = b.Resource_ID
LEFT JOIN CATEGORY cat ON b.Category_ID = cat.Category_ID
LEFT JOIN Resource_Language il ON r.Resource_ID = il.Resource_ID
LEFT JOIN LANGUAGE lg ON il.Language_Code = lg.Language_Code
LEFT JOIN Resource_Tag tw ON r.Resource_ID = tw.Resource_ID
LEFT JOIN TAG t ON tw.Tag_ID = t.Tag_ID
GROUP BY r.Resource_ID, r.Title, r.Publication_Year, p.Name, ctry.Country
ORDER BY r.Title;""",
    },
    {
        "id": 'available-after-2015',
        "category": 'Catalog & Resources',
        "label": 'Available Resources After 2015',
        "description": 'Available resources published after 2015 with access level, publisher, and authors.',
        "roles": ALL_TIERS,
        "sql": """SELECT r.Resource_ID, r.Title, r.Resource_Type, r.Publication_Year, r.Edition,
       al.Level_Name, p.Name AS Publisher,
       GROUP_CONCAT(DISTINCT CONCAT(a.First_Name, ' ', a.Last_Name)
                    ORDER BY a.Last_Name SEPARATOR ', ') AS Authors
FROM RESOURCE r
LEFT JOIN ACCESS_LEVEL al ON r.Level_ID = al.Level_ID
LEFT JOIN PUBLISHES pub ON r.Resource_ID = pub.Resource_ID
LEFT JOIN PUBLISHER p ON pub.Publisher_ID = p.Publisher_ID
LEFT JOIN Resource_Author c ON r.Resource_ID = c.Resource_ID
LEFT JOIN AUTHOR a ON c.Author_ID = a.Author_ID
WHERE r.Status = 'Available' AND r.Publication_Year > 2015
GROUP BY r.Resource_ID, r.Title, r.Resource_Type, r.Publication_Year, r.Edition,
         al.Level_Name, p.Name
ORDER BY r.Publication_Year DESC, r.Title;""",
    },
    {
        "id": 'resources-per-category',
        "category": 'Catalog & Resources',
        "label": 'Resource Count per Category',
        "description": 'Counts resources per category alongside parent category and titles list.',
        "roles": ALL_TIERS,
        "sql": """SELECT cat.Category_ID, cat.Category_Name, parent.Category_Name AS Parent_Category,
       COUNT(DISTINCT b.Resource_ID) AS Resource_Count,
       GROUP_CONCAT(DISTINCT r.Title ORDER BY r.Title SEPARATOR ', ') AS Sample_Titles
FROM CATEGORY cat
JOIN Resource_Category b ON cat.Category_ID = b.Category_ID
JOIN RESOURCE r ON b.Resource_ID = r.Resource_ID
LEFT JOIN CATEGORY parent ON cat.Parent_Category_ID = parent.Category_ID
GROUP BY cat.Category_ID, cat.Category_Name, parent.Category_Name
HAVING COUNT(DISTINCT b.Resource_ID) >= 1
ORDER BY Resource_Count DESC, cat.Category_Name;""",
    },
    {
        "id": 'languages-library',
        "category": 'Catalog & Resources',
        "label": 'Languages in the Library',
        "description": 'Counts resources available per language with resource types and titles.',
        "roles": ALL_TIERS,
        "sql": """SELECT l.Language_Code, l.Language_Name,
       COUNT(DISTINCT il.Resource_ID) AS Resource_Count,
       GROUP_CONCAT(DISTINCT r.Resource_Type ORDER BY r.Resource_Type SEPARATOR ', ') AS Resource_Types,
       GROUP_CONCAT(DISTINCT r.Title ORDER BY r.Title SEPARATOR ', ') AS Titles
FROM LANGUAGE l
JOIN Resource_Language il ON l.Language_Code = il.Language_Code
JOIN RESOURCE r ON il.Resource_ID = r.Resource_ID
GROUP BY l.Language_Code, l.Language_Name
ORDER BY Resource_Count DESC, l.Language_Name;""",
    },
    {
        "id": 'chapters-per-resource',
        "category": 'Catalog & Resources',
        "label": 'Chapters per Resource',
        "description": 'Counts chapters per resource with publisher, access level, and chapter titles.',
        "roles": ALL_TIERS,
        "sql": """SELECT r.Resource_ID, r.Title, p.Name AS Publisher, al.Level_Name,
       COUNT(DISTINCT ch.Chapter_No) AS Total_Chapters,
       GROUP_CONCAT(DISTINCT ch.Chapter_Title ORDER BY ch.Chapter_No SEPARATOR ', ') AS Chapters
FROM RESOURCE r
JOIN CHAPTER ch ON r.Resource_ID = ch.Resource_ID
LEFT JOIN PUBLISHES pub ON r.Resource_ID = pub.Resource_ID
LEFT JOIN PUBLISHER p ON pub.Publisher_ID = p.Publisher_ID
LEFT JOIN ACCESS_LEVEL al ON r.Level_ID = al.Level_ID
GROUP BY r.Resource_ID, r.Title, p.Name, al.Level_Name
ORDER BY Total_Chapters DESC, r.Title;""",
    },
    {
        "id": 'series-resource-count',
        "category": 'Catalog & Resources',
        "label": 'Series by Resource Count',
        "description": 'Counts resources per series with ISSN, series type, and included titles.',
        "roles": ALL_TIERS,
        "sql": """SELECT sr.Series_ID, sr.Title AS Series_Title, sr.Series_Type, sr.ISSN,
       COUNT(DISTINCT po.Resource_ID) AS Total_Resources,
       GROUP_CONCAT(DISTINCT r.Title ORDER BY r.Title SEPARATOR ', ') AS Resources
FROM SERIES sr
JOIN PART_OF po ON sr.Series_ID = po.Series_ID
JOIN RESOURCE r ON po.Resource_ID = r.Resource_ID
GROUP BY sr.Series_ID, sr.Title, sr.Series_Type, sr.ISSN
ORDER BY Total_Resources DESC, sr.Title;""",
    },
    {
        "id": 'publishers-resource-count',
        "category": 'Catalog & Resources',
        "label": 'Publishers by Resource Count',
        "description": 'Counts published resources per publisher with city, country, phones, and titles.',
        "roles": ALL_TIERS,
        "sql": """SELECT p.Publisher_ID, p.Name AS Publisher_Name, p.City, c.Country, p.Email,
       COUNT(DISTINCT pub.Resource_ID) AS Total_Resources,
       GROUP_CONCAT(DISTINCT pp.Phone ORDER BY pp.Phone SEPARATOR ', ') AS Phones,
       GROUP_CONCAT(DISTINCT r.Title ORDER BY r.Title SEPARATOR ', ') AS Titles
FROM PUBLISHER p
LEFT JOIN CITY c ON p.City = c.City
JOIN PUBLISHES pub ON p.Publisher_ID = pub.Publisher_ID
JOIN RESOURCE r ON pub.Resource_ID = r.Resource_ID
LEFT JOIN PUBLISHER_PHONE pp ON p.Publisher_ID = pp.Publisher_ID
GROUP BY p.Publisher_ID, p.Name, p.City, c.Country, p.Email
ORDER BY Total_Resources DESC, p.Name;""",
    },
    {
        "id": 'highest-rated',
        "category": 'Reader Engagement & Reviews',
        "label": 'Highest-Rated Resources',
        "description": 'Resources averaging 4+ stars with reviewers, publisher, and category details.',
        "roles": ALL_TIERS,
        "sql": """SELECT r.Resource_ID, r.Title, p.Name AS Publisher,
       ROUND(AVG(rv.Rating), 2) AS Avg_Rating,
       COUNT(DISTINCT rv.Review_ID) AS Review_Count,
       GROUP_CONCAT(DISTINCT cat.Category_Name ORDER BY cat.Category_Name SEPARATOR ', ') AS Categories,
       GROUP_CONCAT(DISTINCT CONCAT(u.First_Name, ' ', u.Last_Name)
                    ORDER BY u.Last_Name SEPARATOR ', ') AS Reviewers
FROM RESOURCE r
JOIN REVIEW rv ON r.Resource_ID = rv.Resource_ID
LEFT JOIN USER u ON rv.User_ID = u.User_ID
LEFT JOIN PUBLISHES pub ON r.Resource_ID = pub.Resource_ID
LEFT JOIN PUBLISHER p ON pub.Publisher_ID = p.Publisher_ID
LEFT JOIN Resource_Category b ON r.Resource_ID = b.Resource_ID
LEFT JOIN CATEGORY cat ON b.Category_ID = cat.Category_ID
GROUP BY r.Resource_ID, r.Title, p.Name
HAVING AVG(rv.Rating) >= 4
ORDER BY Avg_Rating DESC, Review_Count DESC;""",
    },
    {
        "id": 'most-downloaded',
        "category": 'Reader Engagement & Reviews',
        "label": 'Most Downloaded Resources',
        "description": 'Top 10 most downloaded resources with formats, categories, and access level.',
        "roles": ALL_TIERS,
        "sql": """SELECT r.Resource_ID, r.Title, r.Resource_Type, al.Level_Name,
       COUNT(DISTINCT d.Download_ID) AS Total_Downloads,
       GROUP_CONCAT(DISTINCT ff.Format_Name ORDER BY ff.Format_Name SEPARATOR ', ') AS Formats,
       GROUP_CONCAT(DISTINCT cat.Category_Name ORDER BY cat.Category_Name SEPARATOR ', ') AS Categories
FROM RESOURCE r
JOIN DOWNLOAD d ON r.Resource_ID = d.Resource_ID
LEFT JOIN ACCESS_LEVEL al ON r.Level_ID = al.Level_ID
LEFT JOIN RESOURCE_FILE rf ON d.Resource_ID = rf.Resource_ID AND d.File_No = rf.File_No
LEFT JOIN FILE_FORMAT ff ON rf.Format_ID = ff.Format_ID
LEFT JOIN Resource_Category b ON r.Resource_ID = b.Resource_ID
LEFT JOIN CATEGORY cat ON b.Category_ID = cat.Category_ID
GROUP BY r.Resource_ID, r.Title, r.Resource_Type, al.Level_Name
ORDER BY Total_Downloads DESC, r.Title
LIMIT 10;""",
    },
    {
        "id": 'most-favorited',
        "category": 'Reader Engagement & Reviews',
        "label": 'Most Favorited Resources',
        "description": 'Top 10 favorited resources with publisher, average rating, and categories.',
        "roles": ALL_TIERS,
        "sql": """SELECT r.Resource_ID, r.Title, p.Name AS Publisher,
       COUNT(DISTINCT f.User_ID) AS Favorite_Count,
       ROUND(AVG(rv.Rating), 2) AS Avg_Rating,
       GROUP_CONCAT(DISTINCT cat.Category_Name ORDER BY cat.Category_Name SEPARATOR ', ') AS Categories
FROM RESOURCE r
JOIN Favorite f ON r.Resource_ID = f.Resource_ID
LEFT JOIN PUBLISHES pub ON r.Resource_ID = pub.Resource_ID
LEFT JOIN PUBLISHER p ON pub.Publisher_ID = p.Publisher_ID
LEFT JOIN REVIEW rv ON r.Resource_ID = rv.Resource_ID
LEFT JOIN Resource_Category b ON r.Resource_ID = b.Resource_ID
LEFT JOIN CATEGORY cat ON b.Category_ID = cat.Category_ID
GROUP BY r.Resource_ID, r.Title, p.Name
ORDER BY Favorite_Count DESC, r.Title
LIMIT 10;""",
    },
    {
        "id": 'reading-lists-size',
        "category": 'Reader Engagement & Reviews',
        "label": 'Public Reading Lists',
        "description": 'Reading lists with owner, visibility, shared user count, and included titles.',
        "roles": ALL_TIERS,
        "sql": """SELECT rl.List_ID, rl.List_Name, rl.Visibility,
       CONCAT(u.First_Name, ' ', u.Last_Name) AS Owner_Name,
       COUNT(DISTINCT c.Resource_ID) AS Total_Items,
       COUNT(DISTINCT sw.User_ID) AS Shared_With_Count,
       GROUP_CONCAT(DISTINCT r.Title ORDER BY c.Item_Order SEPARATOR ', ') AS Resources
FROM READING_LIST rl
JOIN USER u ON rl.User_ID = u.User_ID
LEFT JOIN Reading_List_Item c ON rl.List_ID = c.List_ID
LEFT JOIN RESOURCE r ON c.Resource_ID = r.Resource_ID
LEFT JOIN Reading_List_Share sw ON rl.List_ID = sw.List_ID
GROUP BY rl.List_ID, rl.List_Name, rl.Visibility, u.First_Name, u.Last_Name
ORDER BY Total_Items DESC, rl.List_Name;""",
    },
    {
        "id": 'downloads-by-user',
        "category": 'Reader Engagement & Reviews',
        "label": 'Downloads Grouped by User',
        "description": 'Counts downloads per user with role, email, formats, and downloaded titles.',
        "roles": STAFF_UP,
        "sql": """SELECT u.User_ID, CONCAT(u.First_Name, ' ', u.Last_Name) AS Username,
       u.Email, ro.Role_Name,
       COUNT(DISTINCT d.Download_ID) AS Total_Downloads,
       GROUP_CONCAT(DISTINCT ff.Format_Name ORDER BY ff.Format_Name SEPARATOR ', ') AS Formats,
       GROUP_CONCAT(DISTINCT r.Title ORDER BY r.Title SEPARATOR ', ') AS Titles
FROM USER u
JOIN ROLE ro ON u.Role_ID = ro.Role_ID
JOIN DOWNLOAD d ON u.User_ID = d.User_ID
JOIN RESOURCE_FILE rf ON d.Resource_ID = rf.Resource_ID AND d.File_No = rf.File_No
JOIN RESOURCE r ON rf.Resource_ID = r.Resource_ID
LEFT JOIN FILE_FORMAT ff ON rf.Format_ID = ff.Format_ID
GROUP BY u.User_ID, u.First_Name, u.Last_Name, u.Email, ro.Role_Name
ORDER BY Total_Downloads DESC, Username;""",
    },
    {
        "id": 'reading-sessions-by-user',
        "category": 'Reader Engagement & Reviews',
        "label": 'Reading Sessions by User',
        "description": 'Counts reading sessions per user with role, email, formats, and titles read.',
        "roles": STAFF_UP,
        "sql": """SELECT u.User_ID, CONCAT(u.First_Name, ' ', u.Last_Name) AS Username,
       u.Email, ro.Role_Name,
       COUNT(DISTINCT rs.Session_ID) AS Total_Sessions,
       GROUP_CONCAT(DISTINCT ff.Format_Name ORDER BY ff.Format_Name SEPARATOR ', ') AS Formats,
       GROUP_CONCAT(DISTINCT r.Title ORDER BY r.Title SEPARATOR ', ') AS Titles
FROM USER u
JOIN ROLE ro ON u.Role_ID = ro.Role_ID
JOIN READING_SESSION rs ON u.User_ID = rs.User_ID
JOIN RESOURCE_FILE rf ON rs.Resource_ID = rf.Resource_ID AND rs.File_No = rf.File_No
JOIN RESOURCE r ON rf.Resource_ID = r.Resource_ID
LEFT JOIN FILE_FORMAT ff ON rf.Format_ID = ff.Format_ID
GROUP BY u.User_ID, u.First_Name, u.Last_Name, u.Email, ro.Role_Name
ORDER BY Total_Sessions DESC, Username;""",
    },
    {
        "id": 'bookmarks-by-user',
        "category": 'Reader Engagement & Reviews',
        "label": 'Bookmarks Grouped by User',
        "description": 'Counts bookmarks per user with role, email, labels, and bookmarked titles.',
        "roles": STAFF_UP,
        "sql": """SELECT u.User_ID, CONCAT(u.First_Name, ' ', u.Last_Name) AS Username,
       u.Email, ro.Role_Name,
       COUNT(DISTINCT b.Bookmark_ID) AS Total_Bookmarks,
       GROUP_CONCAT(DISTINCT b.Label ORDER BY b.Label SEPARATOR ', ') AS Labels,
       GROUP_CONCAT(DISTINCT r.Title ORDER BY r.Title SEPARATOR ', ') AS Titles
FROM USER u
JOIN ROLE ro ON u.Role_ID = ro.Role_ID
JOIN BOOKMARK b ON u.User_ID = b.User_ID
JOIN RESOURCE_FILE rf ON b.Resource_ID = rf.Resource_ID AND b.File_No = rf.File_No
JOIN RESOURCE r ON rf.Resource_ID = r.Resource_ID
GROUP BY u.User_ID, u.First_Name, u.Last_Name, u.Email, ro.Role_Name
ORDER BY Total_Bookmarks DESC, Username;""",
    },
    {
        "id": 'annotations-by-user',
        "category": 'Reader Engagement & Reviews',
        "label": 'Annotations Grouped by User',
        "description": 'Counts highlights and annotations per user with colors used and titles.',
        "roles": STAFF_UP,
        "sql": """SELECT u.User_ID, CONCAT(u.First_Name, ' ', u.Last_Name) AS Username,
       u.Email, ro.Role_Name,
       COUNT(DISTINCT a.Annotation_ID) AS Total_Annotations,
       GROUP_CONCAT(DISTINCT a.Color ORDER BY a.Color SEPARATOR ', ') AS Colors_Used,
       GROUP_CONCAT(DISTINCT r.Title ORDER BY r.Title SEPARATOR ', ') AS Titles
FROM USER u
JOIN ROLE ro ON u.Role_ID = ro.Role_ID
JOIN ANNOTATION a ON u.User_ID = a.User_ID
JOIN RESOURCE_FILE rf ON a.Resource_ID = rf.Resource_ID AND a.File_No = rf.File_No
JOIN RESOURCE r ON rf.Resource_ID = r.Resource_ID
GROUP BY u.User_ID, u.First_Name, u.Last_Name, u.Email, ro.Role_Name
ORDER BY Total_Annotations DESC, Username;""",
    },
    {
        "id": 'search-queries-by-user',
        "category": 'Reader Engagement & Reviews',
        "label": 'Search Queries by User',
        "description": 'Counts searches and average result count per user with terms searched.',
        "roles": STAFF_UP,
        "sql": """SELECT u.User_ID, CONCAT(u.First_Name, ' ', u.Last_Name) AS Full_Name,
       u.Email, ro.Role_Name,
       COUNT(DISTINCT sq.Query_ID) AS Total_Searches,
       ROUND(AVG(sq.Result_Count), 2) AS Avg_Results,
       GROUP_CONCAT(DISTINCT sq.Search_Text ORDER BY sq.Searched_At DESC SEPARATOR ', ') AS Search_Terms
FROM USER u
JOIN ROLE ro ON u.Role_ID = ro.Role_ID
JOIN SEARCH_QUERY sq ON u.User_ID = sq.User_ID
GROUP BY u.User_ID, u.First_Name, u.Last_Name, u.Email, ro.Role_Name
ORDER BY Total_Searches DESC, Full_Name;""",
    },
    {
        "id": 'reading-goals-by-user',
        "category": 'Reader Engagement & Reviews',
        "label": 'Reading Goals by User',
        "description": 'Totals reading goals, target pages, and target books per user with goal titles.',
        "roles": STAFF_UP,
        "sql": """SELECT u.User_ID, CONCAT(u.First_Name, ' ', u.Last_Name) AS Full_Name,
       u.Email, ro.Role_Name,
       COUNT(DISTINCT rg.Goal_ID) AS Total_Goals,
       SUM(rg.Target_Pages) AS Total_Target_Pages,
       SUM(rg.Target_Books) AS Total_Target_Books,
       GROUP_CONCAT(DISTINCT rg.Goal_Title ORDER BY rg.Goal_Title SEPARATOR ', ') AS Goal_Titles
FROM USER u
JOIN ROLE ro ON u.Role_ID = ro.Role_ID
JOIN READING_GOAL rg ON u.User_ID = rg.User_ID
GROUP BY u.User_ID, u.First_Name, u.Last_Name, u.Email, ro.Role_Name
ORDER BY Total_Goals DESC, Total_Target_Pages DESC;""",
    },
    {
        "id": 'top-users-achievements',
        "category": 'Reader Engagement & Reviews',
        "label": 'Top Users by Achievements',
        "description": 'Top 10 users by achievement count with role, institution, and earned badges.',
        "roles": STAFF_UP,
        "sql": """SELECT u.User_ID, CONCAT(u.First_Name, ' ', u.Last_Name) AS User_Name,
       ro.Role_Name, inst.Name AS Institution,
       COUNT(DISTINCT e.Achievement_ID) AS Badges_Earned,
       GROUP_CONCAT(DISTINCT ach.Achievement_Name ORDER BY ach.Achievement_Name SEPARATOR ', ') AS Badges
FROM USER u
JOIN ROLE ro ON u.Role_ID = ro.Role_ID
JOIN User_Achievement e ON u.User_ID = e.User_ID
JOIN ACHIEVEMENT ach ON e.Achievement_ID = ach.Achievement_ID
LEFT JOIN MEMBER_OF mo ON u.User_ID = mo.User_ID
LEFT JOIN INSTITUTION inst ON mo.Institution_ID = inst.Institution_ID
GROUP BY u.User_ID, u.First_Name, u.Last_Name, ro.Role_Name, inst.Name
ORDER BY Badges_Earned DESC, User_Name
LIMIT 10;""",
    },
    {
        "id": 'active-users-roles',
        "category": 'Users, Roles & Institutions',
        "label": 'Active Users & Roles',
        "description": 'Active users with role, institution, department, phone numbers, and permissions.',
        "roles": ADMIN_ONLY,
        "sql": """SELECT u.User_ID, CONCAT(u.First_Name, ' ', u.Last_Name) AS User_Name,
       u.Email, u.Account_Status, ro.Role_Name,
       inst.Name AS Institution, dept.Dept_Name AS Department,
       GROUP_CONCAT(DISTINCT up.Phone ORDER BY up.Phone SEPARATOR ', ') AS Phones,
       GROUP_CONCAT(DISTINCT p.Permission_Name ORDER BY p.Permission_Name SEPARATOR ', ') AS Permissions
FROM USER u
JOIN ROLE ro ON u.Role_ID = ro.Role_ID
LEFT JOIN Role_Permission hp ON ro.Role_ID = hp.Role_ID
LEFT JOIN PERMISSION p ON hp.Permission_ID = p.Permission_ID
LEFT JOIN MEMBER_OF mo ON u.User_ID = mo.User_ID
LEFT JOIN INSTITUTION inst ON mo.Institution_ID = inst.Institution_ID
LEFT JOIN AFFILIATED_WITH aff ON u.User_ID = aff.User_ID
LEFT JOIN DEPARTMENT dept ON aff.Department_ID = dept.Department_ID
LEFT JOIN USER_PHONE up ON u.User_ID = up.User_ID
WHERE u.Account_Status = 'Active'
GROUP BY u.User_ID, u.First_Name, u.Last_Name, u.Email, u.Account_Status,
         ro.Role_Name, inst.Name, dept.Dept_Name
ORDER BY ro.Role_Name, User_Name;""",
    },
    {
        "id": 'role-permissions',
        "category": 'Users, Roles & Institutions',
        "label": 'Role Permissions',
        "description": 'Lists each role with user count, assigned permission count, and permission list.',
        "roles": ADMIN_ONLY,
        "sql": """SELECT ro.Role_ID, ro.Role_Name, ro.Description,
       COUNT(DISTINCT u.User_ID) AS User_Count,
       COUNT(DISTINCT hp.Permission_ID) AS Permission_Count,
       GROUP_CONCAT(DISTINCT p.Permission_Name ORDER BY p.Permission_Name SEPARATOR ', ') AS Permissions
FROM ROLE ro
LEFT JOIN USER u ON ro.Role_ID = u.Role_ID
LEFT JOIN Role_Permission hp ON ro.Role_ID = hp.Role_ID
LEFT JOIN PERMISSION p ON hp.Permission_ID = p.Permission_ID
GROUP BY ro.Role_ID, ro.Role_Name, ro.Description
ORDER BY ro.Role_ID;""",
    },
    {
        "id": 'notifications-by-user',
        "category": 'Users, Roles & Institutions',
        "label": 'Notifications by User',
        "description": 'Counts notifications per user with role, email, types, and enabled channels.',
        "roles": ADMIN_ONLY,
        "sql": """SELECT u.User_ID, CONCAT(u.First_Name, ' ', u.Last_Name) AS Full_Name,
       u.Email, ro.Role_Name,
       COUNT(DISTINCT n.Notification_ID) AS Total_Notifications,
       GROUP_CONCAT(DISTINCT n.Type ORDER BY n.Type SEPARATOR ', ') AS Notification_Types,
       GROUP_CONCAT(DISTINCT CONCAT(np.Notification_Type, ':', np.Channel)
                    ORDER BY np.Notification_Type SEPARATOR ', ') AS Channels
FROM USER u
JOIN ROLE ro ON u.Role_ID = ro.Role_ID
JOIN NOTIFICATION n ON u.User_ID = n.User_ID
LEFT JOIN USER_NOTIFICATION_PREFERENCE np ON u.User_ID = np.User_ID AND np.Is_Enabled = 1
GROUP BY u.User_ID, u.First_Name, u.Last_Name, u.Email, ro.Role_Name
ORDER BY Total_Notifications DESC, Full_Name;""",
    },
    {
        "id": 'institutions-by-country',
        "category": 'Users, Roles & Institutions',
        "label": 'Institutions by Country',
        "description": 'Counts institutions per country with cities, institution names, and member count.',
        "roles": ALL_TIERS,
        "sql": """SELECT c.Country,
       COUNT(DISTINCT i.Institution_ID) AS Institution_Count,
       COUNT(DISTINCT mo.User_ID) AS Member_Count,
       GROUP_CONCAT(DISTINCT c.City ORDER BY c.City SEPARATOR ', ') AS Cities,
       GROUP_CONCAT(DISTINCT i.Name ORDER BY i.Name SEPARATOR ', ') AS Institutions
FROM INSTITUTION i
JOIN CITY c ON i.City = c.City
LEFT JOIN MEMBER_OF mo ON i.Institution_ID = mo.Institution_ID
GROUP BY c.Country
HAVING COUNT(DISTINCT i.Institution_ID) >= 1
ORDER BY Institution_Count DESC, c.Country;""",
    },
    {
        "id": 'active-loans',
        "category": 'Loans, Requests & Holds',
        "label": 'Active Loans (Not Returned)',
        "description": 'Unreturned loans with borrower contact, role, resource details, and agreement status.',
        "roles": STAFF_UP,
        "sql": """SELECT l.Loan_ID, CONCAT(u.First_Name, ' ', u.Last_Name) AS Borrower,
       u.Email, ro.Role_Name, r.Title, l.Issue_Date, l.Due_Date, l.Loan_Status,
       la.Agreement_Status,
       GROUP_CONCAT(DISTINCT cat.Category_Name ORDER BY cat.Category_Name SEPARATOR ', ') AS Categories
FROM LOAN l
JOIN USER u ON l.User_ID = u.User_ID
JOIN ROLE ro ON u.Role_ID = ro.Role_ID
JOIN RESOURCE r ON l.Resource_ID = r.Resource_ID
LEFT JOIN LICENSE_AGREEMENT la ON l.Agreement_ID = la.Agreement_ID
LEFT JOIN Resource_Category b ON r.Resource_ID = b.Resource_ID
LEFT JOIN CATEGORY cat ON b.Category_ID = cat.Category_ID
WHERE l.Return_Date IS NULL
GROUP BY l.Loan_ID, u.First_Name, u.Last_Name, u.Email, ro.Role_Name,
         r.Title, l.Issue_Date, l.Due_Date, l.Loan_Status, la.Agreement_Status
ORDER BY l.Due_Date, Borrower;""",
    },
    {
        "id": 'top-15-loans-users',
        "category": 'Loans, Requests & Holds',
        "label": 'Top 15 Users by Loans',
        "description": 'Top 15 borrowers with role, institution, total loans, and borrowed titles.',
        "roles": STAFF_UP,
        "sql": """SELECT u.User_ID, CONCAT(u.First_Name, ' ', u.Last_Name) AS Full_Name,
       u.Email, ro.Role_Name, inst.Name AS Institution,
       COUNT(DISTINCT l.Loan_ID) AS Total_Loans,
       GROUP_CONCAT(DISTINCT r.Title ORDER BY r.Title SEPARATOR ', ') AS Borrowed_Titles
FROM USER u
JOIN ROLE ro ON u.Role_ID = ro.Role_ID
JOIN LOAN l ON u.User_ID = l.User_ID
JOIN RESOURCE r ON l.Resource_ID = r.Resource_ID
LEFT JOIN MEMBER_OF mo ON u.User_ID = mo.User_ID
LEFT JOIN INSTITUTION inst ON mo.Institution_ID = inst.Institution_ID
GROUP BY u.User_ID, u.First_Name, u.Last_Name, u.Email, ro.Role_Name, inst.Name
ORDER BY Total_Loans DESC, Full_Name
LIMIT 15;""",
    },
    {
        "id": 'resources-most-loans',
        "category": 'Loans, Requests & Holds',
        "label": 'Resources with Most Loans',
        "description": 'Counts loans per resource with publisher, access level, categories, and borrowers.',
        "roles": STAFF_SEC_ADMIN,
        "sql": """SELECT r.Resource_ID, r.Title, r.Resource_Type, p.Name AS Publisher, al.Level_Name,
       COUNT(DISTINCT l.Loan_ID) AS Total_Loans,
       COUNT(DISTINCT l.User_ID) AS Distinct_Borrowers,
       GROUP_CONCAT(DISTINCT cat.Category_Name ORDER BY cat.Category_Name SEPARATOR ', ') AS Categories
FROM RESOURCE r
JOIN LOAN l ON r.Resource_ID = l.Resource_ID
LEFT JOIN PUBLISHES pub ON r.Resource_ID = pub.Resource_ID
LEFT JOIN PUBLISHER p ON pub.Publisher_ID = p.Publisher_ID
LEFT JOIN ACCESS_LEVEL al ON r.Level_ID = al.Level_ID
LEFT JOIN Resource_Category b ON r.Resource_ID = b.Resource_ID
LEFT JOIN CATEGORY cat ON b.Category_ID = cat.Category_ID
GROUP BY r.Resource_ID, r.Title, r.Resource_Type, p.Name, al.Level_Name
ORDER BY Total_Loans DESC, r.Title;""",
    },
    {
        "id": 'resource-files-most-loans',
        "category": 'Loans, Requests & Holds',
        "label": 'Resource Files with Most Loans',
        "description": 'Counts loans linked to each resource file with format, size, and storage regions.',
        "roles": STAFF_UP,
        "sql": """SELECT rf.Resource_ID, rf.File_No, r.Title, ff.Format_Name, rf.File_Size,
       COUNT(DISTINCT l.Loan_ID) AS Total_Loans,
       GROUP_CONCAT(DISTINCT sl.Region ORDER BY sl.Region SEPARATOR ', ') AS Storage_Regions
FROM RESOURCE_FILE rf
JOIN RESOURCE r ON rf.Resource_ID = r.Resource_ID
JOIN LOAN l ON rf.Resource_ID = l.Resource_ID
LEFT JOIN FILE_FORMAT ff ON rf.Format_ID = ff.Format_ID
LEFT JOIN RESOURCE_COPY rc ON rf.Resource_ID = rc.Resource_ID AND rf.File_No = rc.File_No
LEFT JOIN STORAGE_LOCATION sl ON rc.Location_ID = sl.Location_ID
GROUP BY rf.Resource_ID, rf.File_No, r.Title, ff.Format_Name, rf.File_Size
ORDER BY Total_Loans DESC, r.Title;""",
    },
    {
        "id": 'holds-by-user',
        "category": 'Loans, Requests & Holds',
        "label": 'Holds by User',
        "description": 'Counts holds per user with role, email, hold statuses, and requested titles.',
        "roles": STAFF_UP,
        "sql": """SELECT u.User_ID, CONCAT(u.First_Name, ' ', u.Last_Name) AS Full_Name,
       u.Email, ro.Role_Name,
       COUNT(DISTINCT h.Hold_ID) AS Total_Holds,
       GROUP_CONCAT(DISTINCT h.Hold_Status ORDER BY h.Hold_Status SEPARATOR ', ') AS Statuses,
       GROUP_CONCAT(DISTINCT r.Title ORDER BY r.Title SEPARATOR ', ') AS Held_Titles
FROM USER u
JOIN ROLE ro ON u.Role_ID = ro.Role_ID
JOIN HOLD h ON u.User_ID = h.User_ID
JOIN RESOURCE r ON h.Resource_ID = r.Resource_ID
GROUP BY u.User_ID, u.First_Name, u.Last_Name, u.Email, ro.Role_Name
ORDER BY Total_Holds DESC, Full_Name;""",
    },
    {
        "id": 'pending-requests',
        "category": 'Loans, Requests & Holds',
        "label": 'Pending Resource Requests',
        "description": 'Pending requests with requester role, assigned handler, and linked fulfilled titles.',
        "roles": STAFF_UP,
        "sql": """SELECT rr.Request_ID, CONCAT(u.First_Name, ' ', u.Last_Name) AS Requested_By,
       u.Email, ro.Role_Name, rr.Requested_Title, rr.Requested_Author,
       rr.Requested_At, rr.Request_Status,
       GROUP_CONCAT(DISTINCT CONCAT(h_u.First_Name, ' ', h_u.Last_Name)
                    ORDER BY h_u.Last_Name SEPARATOR ', ') AS Assigned_Handlers
FROM RESOURCE_REQUEST rr
JOIN USER u ON rr.User_ID = u.User_ID
JOIN ROLE ro ON u.Role_ID = ro.Role_ID
LEFT JOIN HANDLES_REQUEST hr ON rr.Request_ID = hr.Request_ID
LEFT JOIN USER h_u ON hr.User_ID = h_u.User_ID
WHERE rr.Request_Status = 'Pending'
GROUP BY rr.Request_ID, u.First_Name, u.Last_Name, u.Email, ro.Role_Name,
         rr.Requested_Title, rr.Requested_Author, rr.Requested_At, rr.Request_Status
ORDER BY rr.Requested_At;""",
    },
    {
        "id": 'revenue-by-method',
        "category": 'Subscriptions, Billing & Licensing',
        "label": 'Revenue by Payment Method',
        "description": 'Paid revenue per payment method with invoice count, currency, and average payment.',
        "roles": STAFF_UP,
        "sql": """SELECT p.Method, i.Currency,
       COUNT(DISTINCT p.Payment_ID) AS Payment_Count,
       COUNT(DISTINCT i.Invoice_ID) AS Invoice_Count,
       SUM(p.Amount) AS Total_Revenue,
       ROUND(AVG(p.Amount), 2) AS Avg_Payment,
       GROUP_CONCAT(DISTINCT sp.Plan_Name ORDER BY sp.Plan_Name SEPARATOR ', ') AS Plans_Covered
FROM PAYMENT p
JOIN INVOICE i ON p.Invoice_ID = i.Invoice_ID
LEFT JOIN SUBSCRIPTION s ON i.Subscription_ID = s.Subscription_ID
LEFT JOIN SUBSCRIPTION_PLAN sp ON s.Plan_ID = sp.Plan_ID
WHERE p.Payment_Status = 'Paid'
GROUP BY p.Method, i.Currency
ORDER BY Total_Revenue DESC;""",
    },
    {
        "id": 'plan-revenue',
        "category": 'Subscriptions, Billing & Licensing',
        "label": 'Subscription Plan Revenue',
        "description": 'Subscribers and revenue per plan with seat limit, access level, and promo codes.',
        "roles": STAFF_UP,
        "sql": """SELECT sp.Plan_ID, sp.Plan_Name, sp.Plan_Type, pt.Max_Seats, al.Level_Name,
       COUNT(DISTINCT s.Subscription_ID) AS Subscribers,
       SUM(s.Agreed_Price) AS Total_Value,
       GROUP_CONCAT(DISTINCT pc.Code ORDER BY pc.Code SEPARATOR ', ') AS Promo_Codes
FROM SUBSCRIPTION_PLAN sp
JOIN SUBSCRIPTION s ON sp.Plan_ID = s.Plan_ID
LEFT JOIN PLAN_TYPE pt ON sp.Plan_Type = pt.Plan_Type
LEFT JOIN ACCESS_LEVEL al ON sp.Level_ID = al.Level_ID
LEFT JOIN Promo_Plan ap ON sp.Plan_ID = ap.Plan_ID
LEFT JOIN PROMO_CODE pc ON ap.Promo_ID = pc.Promo_ID
GROUP BY sp.Plan_ID, sp.Plan_Name, sp.Plan_Type, pt.Max_Seats, al.Level_Name
ORDER BY Total_Value DESC, sp.Plan_Name;""",
    },
    {
        "id": 'plan-highest-promo',
        "category": 'Subscriptions, Billing & Licensing',
        "label": 'Plans with Highest Promo Discount',
        "description": 'Maximum promo discount per plan with seat count, access level, and promo codes.',
        "roles": ALL_TIERS,
        "sql": """SELECT sp.Plan_ID, sp.Plan_Name, sp.Price, pt.Max_Seats, al.Level_Name,
       MAX(pc.Discount_Percent) AS Highest_Discount,
       GROUP_CONCAT(DISTINCT pc.Code ORDER BY pc.Code SEPARATOR ', ') AS Promo_Codes
FROM SUBSCRIPTION_PLAN sp
JOIN Promo_Plan ap ON sp.Plan_ID = ap.Plan_ID
JOIN PROMO_CODE pc ON ap.Promo_ID = pc.Promo_ID
LEFT JOIN PLAN_TYPE pt ON sp.Plan_Type = pt.Plan_Type
LEFT JOIN ACCESS_LEVEL al ON sp.Level_ID = al.Level_ID
GROUP BY sp.Plan_ID, sp.Plan_Name, sp.Price, pt.Max_Seats, al.Level_Name
ORDER BY Highest_Discount DESC, sp.Plan_Name;""",
    },
    {
        "id": 'subscriptions-by-user',
        "category": 'Subscriptions, Billing & Licensing',
        "label": 'Subscriptions by User',
        "description": 'Totals subscriptions and value per user with role, plans, and redeemed promo codes.',
        "roles": ADMIN_ONLY,
        "sql": """SELECT u.User_ID, CONCAT(u.First_Name, ' ', u.Last_Name) AS Full_Name,
       u.Email, ro.Role_Name,
       COUNT(DISTINCT s.Subscription_ID) AS Total_Subscriptions,
       SUM(s.Agreed_Price) AS Total_Subscription_Value,
       GROUP_CONCAT(DISTINCT sp.Plan_Name ORDER BY sp.Plan_Name SEPARATOR ', ') AS Plans,
       GROUP_CONCAT(DISTINCT pc.Code ORDER BY pc.Code SEPARATOR ', ') AS Redeemed_Promos
FROM USER u
JOIN ROLE ro ON u.Role_ID = ro.Role_ID
JOIN HOLDS h ON u.User_ID = h.User_ID
JOIN SUBSCRIPTION s ON h.Subscription_ID = s.Subscription_ID
JOIN SUBSCRIPTION_PLAN sp ON s.Plan_ID = sp.Plan_ID
LEFT JOIN REDEEMS rd ON s.Subscription_ID = rd.Subscription_ID
LEFT JOIN PROMO_CODE pc ON rd.Promo_ID = pc.Promo_ID
GROUP BY u.User_ID, u.First_Name, u.Last_Name, u.Email, ro.Role_Name
ORDER BY Total_Subscriptions DESC, Total_Subscription_Value DESC;""",
    },
    {
        "id": 'invoices-by-user',
        "category": 'Subscriptions, Billing & Licensing',
        "label": 'Invoices by User',
        "description": 'Invoice totals and highest invoice per user with role, currency, and invoice numbers.',
        "roles": ADMIN_ONLY,
        "sql": """SELECT u.User_ID, CONCAT(u.First_Name, ' ', u.Last_Name) AS Full_Name,
       u.Email, ro.Role_Name, i.Currency,
       COUNT(DISTINCT i.Invoice_ID) AS Total_Invoices,
       SUM(i.Total_Amount) AS Total_Billed,
       MAX(i.Total_Amount) AS Highest_Invoice,
       GROUP_CONCAT(DISTINCT i.Invoice_Number ORDER BY i.Invoice_Number SEPARATOR ', ') AS Invoice_Numbers
FROM USER u
JOIN ROLE ro ON u.Role_ID = ro.Role_ID
JOIN HOLDS h ON u.User_ID = h.User_ID
JOIN SUBSCRIPTION s ON h.Subscription_ID = s.Subscription_ID
JOIN INVOICE i ON s.Subscription_ID = i.Subscription_ID
GROUP BY u.User_ID, u.First_Name, u.Last_Name, u.Email, ro.Role_Name, i.Currency
ORDER BY Total_Billed DESC, Full_Name;""",
    },
    {
        "id": 'payments-by-user',
        "category": 'Subscriptions, Billing & Licensing',
        "label": 'Payments by User',
        "description": 'Payment totals and averages per user with role, payment methods, and statuses.',
        "roles": ADMIN_ONLY,
        "sql": """SELECT u.User_ID, CONCAT(u.First_Name, ' ', u.Last_Name) AS Full_Name,
       u.Email, ro.Role_Name,
       COUNT(DISTINCT p.Payment_ID) AS Total_Payments,
       SUM(p.Amount) AS Total_Paid,
       ROUND(AVG(p.Amount), 2) AS Avg_Payment,
       GROUP_CONCAT(DISTINCT p.Method ORDER BY p.Method SEPARATOR ', ') AS Methods,
       GROUP_CONCAT(DISTINCT p.Payment_Status ORDER BY p.Payment_Status SEPARATOR ', ') AS Statuses
FROM USER u
JOIN ROLE ro ON u.Role_ID = ro.Role_ID
JOIN HOLDS h ON u.User_ID = h.User_ID
JOIN SUBSCRIPTION s ON h.Subscription_ID = s.Subscription_ID
JOIN INVOICE i ON s.Subscription_ID = i.Subscription_ID
JOIN PAYMENT p ON i.Invoice_ID = p.Invoice_ID
GROUP BY u.User_ID, u.First_Name, u.Last_Name, u.Email, ro.Role_Name
ORDER BY Total_Paid DESC, Full_Name;""",
    },
    {
        "id": 'users-most-refunds',
        "category": 'Subscriptions, Billing & Licensing',
        "label": 'Users with Most Refunds',
        "description": 'Refund counts and totals per user across subscriptions, invoices, and payments.',
        "roles": ADMIN_ONLY,
        "sql": """SELECT u.User_ID, CONCAT(u.First_Name, ' ', u.Last_Name) AS Full_Name,
       u.Email, ro.Role_Name,
       COUNT(DISTINCT rf.Refund_ID) AS Total_Refunds,
       SUM(rf.Refund_Amount) AS Total_Refund_Amount,
       GROUP_CONCAT(DISTINCT rf.Refund_Status ORDER BY rf.Refund_Status SEPARATOR ', ') AS Refund_Statuses,
       GROUP_CONCAT(DISTINCT rf.Reason ORDER BY rf.Refund_ID SEPARATOR ', ') AS Reasons
FROM USER u
JOIN ROLE ro ON u.Role_ID = ro.Role_ID
JOIN HOLDS h ON u.User_ID = h.User_ID
JOIN SUBSCRIPTION s ON h.Subscription_ID = s.Subscription_ID
JOIN INVOICE i ON s.Subscription_ID = i.Subscription_ID
JOIN PAYMENT p ON i.Invoice_ID = p.Invoice_ID
JOIN REFUND rf ON p.Payment_ID = rf.Payment_ID
GROUP BY u.User_ID, u.First_Name, u.Last_Name, u.Email, ro.Role_Name
ORDER BY Total_Refunds DESC, Total_Refund_Amount DESC;""",
    },
    {
        "id": 'refund-summary',
        "category": 'Subscriptions, Billing & Licensing',
        "label": 'Refund Summary by Status',
        "description": 'Refund totals per status with payment methods, currencies, and average amount.',
        "roles": STAFF_UP,
        "sql": """SELECT rf.Refund_Status, i.Currency,
       COUNT(DISTINCT rf.Refund_ID) AS Refund_Count,
       SUM(rf.Refund_Amount) AS Total_Refunded,
       ROUND(AVG(rf.Refund_Amount), 2) AS Avg_Refund,
       GROUP_CONCAT(DISTINCT p.Method ORDER BY p.Method SEPARATOR ', ') AS Payment_Methods
FROM REFUND rf
JOIN PAYMENT p ON rf.Payment_ID = p.Payment_ID
JOIN INVOICE i ON p.Invoice_ID = i.Invoice_ID
GROUP BY rf.Refund_Status, i.Currency
ORDER BY Total_Refunded DESC;""",
    },
    {
        "id": 'license-most-users',
        "category": 'Subscriptions, Billing & Licensing',
        "label": 'License with Most Users',
        "description": 'Distinct borrowers per license with license type, terms, and rights holders.',
        "roles": STAFF_UP,
        "sql": """SELECT li.License_ID, li.License_Name, li.License_Type, lt.Terms,
       COUNT(DISTINCT l.User_ID) AS Total_Users,
       COUNT(DISTINCT la.Agreement_ID) AS Agreement_Count,
       GROUP_CONCAT(DISTINCT rh.Holder_Name ORDER BY rh.Holder_Name SEPARATOR ', ') AS Rights_Holders
FROM LICENSE li
JOIN LICENSE_TYPE lt ON li.License_Type = lt.License_Type
JOIN LICENSE_AGREEMENT la ON li.License_ID = la.License_ID
JOIN LOAN l ON la.Agreement_ID = l.Agreement_ID
LEFT JOIN RIGHTS_HOLDER rh ON la.Holder_ID = rh.Holder_ID
GROUP BY li.License_ID, li.License_Name, li.License_Type, lt.Terms
ORDER BY Total_Users DESC, li.License_Name;""",
    },
    {
        "id": 'license-agreements-summary',
        "category": 'Subscriptions, Billing & Licensing',
        "label": 'License Agreements Summary',
        "description": 'Covered resources and loans per agreement with rights holder, license, and titles.',
        "roles": STAFF_UP,
        "sql": """SELECT la.Agreement_ID, la.Agreement_Status, rh.Holder_Name, li.License_Name,
       la.Max_Concurrent_Loans,
       COUNT(DISTINCT c.Resource_ID) AS Total_Resources,
       COUNT(DISTINCT l.Loan_ID) AS Total_Loans,
       GROUP_CONCAT(DISTINCT r.Title ORDER BY r.Title SEPARATOR ', ') AS Covered_Titles
FROM LICENSE_AGREEMENT la
LEFT JOIN RIGHTS_HOLDER rh ON la.Holder_ID = rh.Holder_ID
LEFT JOIN LICENSE li ON la.License_ID = li.License_ID
LEFT JOIN License_Coverage c ON la.Agreement_ID = c.Agreement_ID
LEFT JOIN RESOURCE r ON c.Resource_ID = r.Resource_ID
LEFT JOIN LOAN l ON la.Agreement_ID = l.Agreement_ID
GROUP BY la.Agreement_ID, la.Agreement_Status, rh.Holder_Name, li.License_Name, la.Max_Concurrent_Loans
ORDER BY Total_Loans DESC, la.Agreement_ID;""",
    },
    {
        "id": 'open-takedowns',
        "category": 'Preservation, Storage & Rights',
        "label": 'Open Takedown Requests',
        "description": 'Unresolved takedown requests with claimant, resource, raising holder, and reviewers.',
        "roles": STAFF_SEC_ADMIN,
        "sql": """SELECT t.Takedown_ID, r.Title, cl.Claimant_Name, t.Claimant_Email,
       t.Reason, t.Requested_At, t.Request_Status,
       GROUP_CONCAT(DISTINCT rh.Holder_Name ORDER BY rh.Holder_Name SEPARATOR ', ') AS Raised_By_Holders,
       GROUP_CONCAT(DISTINCT CONCAT(u.First_Name, ' ', u.Last_Name)
                    ORDER BY u.Last_Name SEPARATOR ', ') AS Deciders
FROM TAKEDOWN_REQUEST t
JOIN RESOURCE r ON t.Resource_ID = r.Resource_ID
JOIN CLAIMANT cl ON t.Claimant_Email = cl.Claimant_Email
LEFT JOIN RAISES_TAKEDOWN rt ON t.Takedown_ID = rt.Takedown_ID
LEFT JOIN RIGHTS_HOLDER rh ON rt.Holder_ID = rh.Holder_ID
LEFT JOIN DECIDES_TAKEDOWN dt ON t.Takedown_ID = dt.Takedown_ID
LEFT JOIN USER u ON dt.User_ID = u.User_ID
WHERE t.Request_Status = 'Open'
GROUP BY t.Takedown_ID, r.Title, cl.Claimant_Name, t.Claimant_Email,
         t.Reason, t.Requested_At, t.Request_Status
ORDER BY t.Requested_At;""",
    },
    {
        "id": 'copies-by-region',
        "category": 'Preservation, Storage & Rights',
        "label": 'Preservation Copies by Region',
        "description": 'Resource copies grouped by region and storage type with event count and titles.',
        "roles": STAFF_SEC_ADMIN,
        "sql": """SELECT sl.Region, sl.Storage_Type,
       COUNT(DISTINCT rc.Copy_ID) AS Copy_Count,
       COUNT(DISTINCT pe.Event_ID) AS Preservation_Events,
       GROUP_CONCAT(DISTINCT rc.Copy_Status ORDER BY rc.Copy_Status SEPARATOR ', ') AS Statuses,
       GROUP_CONCAT(DISTINCT r.Title ORDER BY r.Title SEPARATOR ', ') AS Stored_Titles
FROM RESOURCE_COPY rc
JOIN STORAGE_LOCATION sl ON rc.Location_ID = sl.Location_ID
LEFT JOIN RESOURCE r ON rc.Resource_ID = r.Resource_ID
LEFT JOIN PRESERVATION_EVENT pe ON rc.Copy_ID = pe.Copy_ID
GROUP BY sl.Region, sl.Storage_Type
ORDER BY Copy_Count DESC, sl.Region;""",
    },
    {
        "id": 'storage-by-format',
        "category": 'Preservation, Storage & Rights',
        "label": 'Storage Usage by File Format',
        "description": 'File counts and total bytes per format with MIME type, preservation flag, and titles.',
        "roles": STAFF_SEC_ADMIN,
        "sql": """SELECT ff.Format_ID, ff.Format_Name, ff.MIME_Type, ff.Extension, ff.Is_Preservation_Format,
       COUNT(DISTINCT rf.Resource_ID) AS File_Count,
       SUM(rf.File_Size) AS Total_Bytes,
       ROUND(AVG(rf.File_Size), 0) AS Avg_Bytes,
       GROUP_CONCAT(DISTINCT r.Title ORDER BY r.Title SEPARATOR ', ') AS Sample_Titles
FROM FILE_FORMAT ff
JOIN RESOURCE_FILE rf ON ff.Format_ID = rf.Format_ID
LEFT JOIN RESOURCE r ON rf.Resource_ID = r.Resource_ID
GROUP BY ff.Format_ID, ff.Format_Name, ff.MIME_Type, ff.Extension, ff.Is_Preservation_Format
ORDER BY Total_Bytes DESC, ff.Format_Name;""",
    },
    {
        "id": 'open-incidents-severity',
        "category": 'Security & Incident Response',
        "label": 'Open Incidents by Severity',
        "description": 'Open incidents by severity with total impact, incident codes, linked CVEs, and analysts.',
        "roles": SEC_ADMIN,
        "sql": """SELECT inc.Severity,
       COUNT(DISTINCT inc.Incident_ID) AS Incident_Count,
       SUM(inc.Estimated_Impact_USD) AS Total_Impact,
       GROUP_CONCAT(DISTINCT inc.Incident_Code ORDER BY inc.Incident_Code SEPARATOR ', ') AS Incident_Codes,
       GROUP_CONCAT(DISTINCT v.CVE_Code ORDER BY v.CVE_Code SEPARATOR ', ') AS Linked_CVEs,
       GROUP_CONCAT(DISTINCT CONCAT(u.First_Name, ' ', u.Last_Name)
                    ORDER BY u.Last_Name SEPARATOR ', ') AS Assigned_Analysts
FROM INCIDENT inc
LEFT JOIN Incident_Vulnerability lt ON inc.Incident_ID = lt.Incident_ID
LEFT JOIN VULNERABILITY v ON lt.Vulnerability_ID = v.Vulnerability_ID
LEFT JOIN INVESTIGATION inv ON inc.Incident_ID = inv.Incident_ID
LEFT JOIN ANALYST a ON inv.Analyst_ID = a.Analyst_ID
LEFT JOIN USER u ON a.User_ID = u.User_ID
WHERE inc.Status = 'Open'
GROUP BY inc.Severity
ORDER BY Total_Impact DESC;""",
    },
    {
        "id": 'unpatched-vulns',
        "category": 'Security & Incident Response',
        "label": 'Unpatched High/Critical CVEs',
        "description": 'Unpatched High/Critical vulnerabilities with CVSS band, affected devices, and incidents.',
        "roles": SEC_ADMIN,
        "sql": """SELECT v.Vulnerability_ID, v.CVE_Code, v.Title, v.CVSS_Score, cr.Severity,
       v.Published_Date,
       COUNT(DISTINCT dv.Device_ID) AS Affected_Devices,
       GROUP_CONCAT(DISTINCT dv.Device_ID ORDER BY dv.Device_ID SEPARATOR ', ') AS Device_IDs,
       GROUP_CONCAT(DISTINCT inc.Incident_Code ORDER BY inc.Incident_Code SEPARATOR ', ') AS Linked_Incidents
FROM VULNERABILITY v
JOIN CVSS_RATING cr ON v.CVSS_Score = cr.CVSS_Score
LEFT JOIN DEVICE_VULNERABILITY dv ON v.Vulnerability_ID = dv.Vulnerability_ID
LEFT JOIN Incident_Vulnerability lt ON v.Vulnerability_ID = lt.Vulnerability_ID
LEFT JOIN INCIDENT inc ON lt.Incident_ID = inc.Incident_ID
WHERE v.Patch_Available = 0 AND cr.Severity IN ('High', 'Critical')
GROUP BY v.Vulnerability_ID, v.CVE_Code, v.Title, v.CVSS_Score, cr.Severity, v.Published_Date
ORDER BY v.CVSS_Score DESC, v.CVE_Code;""",
    },
    {
        "id": 'analyst-workload',
        "category": 'Security & Incident Response',
        "label": 'Analyst Workload (Hours)',
        "description": 'Investigation hours per analyst with role, specialization, evidence count, and incidents.',
        "roles": SEC_ADMIN,
        "sql": """SELECT a.Analyst_ID, CONCAT(u.First_Name, ' ', u.Last_Name) AS Analyst_Name,
       u.Email, a.Analyst_Tier, a.Specialization,
       COUNT(DISTINCT inv.Investigation_ID) AS Investigation_Count,
       COUNT(DISTINCT ev.Evidence_ID) AS Evidence_Items,
       SUM(inv.Hours_Spent) AS Total_Hours,
       GROUP_CONCAT(DISTINCT inc.Incident_Code ORDER BY inc.Incident_Code SEPARATOR ', ') AS Incidents
FROM ANALYST a
JOIN USER u ON a.User_ID = u.User_ID
JOIN INVESTIGATION inv ON a.Analyst_ID = inv.Analyst_ID
LEFT JOIN INCIDENT inc ON inv.Incident_ID = inc.Incident_ID
LEFT JOIN EVIDENCE ev ON inv.Investigation_ID = ev.Investigation_ID
GROUP BY a.Analyst_ID, u.First_Name, u.Last_Name, u.Email, a.Analyst_Tier, a.Specialization
ORDER BY Total_Hours DESC, Analyst_Name;""",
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


from quick_updates import quick_bp
from quick_deletes import delete_bp
app.register_blueprint(quick_bp)
app.register_blueprint(delete_bp)

if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=False)
