# E-Library Portal — Complete Buttons & SQL Queries Report

- **Generated:** 2026-12-22 17:19:13
- **Database:** `elibrary` (MariaDB `11.8.6`, **116 tables**, **2322 total rows**, post-migration)
- **Total Report Buttons:** **54** (each sidebar item has a **Run** button + an **SQL** button)
- **SQL Viewer:** Pinned at the bottom-right corner of the UI (hidden until clicked)
- **Schema Migration:** See `migration.sql` (18 tables renamed, surrogate PKs on `DEPARTMENT`/`Seat_Assignment`/`Metadata_Value`, multivalued `Resource_Author_Contribution_Role`)

## 1. Authentication SQL (Login Page)

```sql
SELECT u.User_ID, u.First_Name, u.Last_Name, u.Email,
       u.Account_Status, r.Role_ID, r.Role_Name
FROM USER u
JOIN ROLE r ON u.Role_ID = r.Role_ID
WHERE u.Email = %s
  AND u.Password_Hash = SHA2(%s, 256);
```

## 2. Role-Based Access Matrix

| Tier | Roles Included | Report Buttons | Browsable Tables |
|---|---|---|---|
| **ADMIN** | System Admin, Institution Admin, Senior Librarian | 54 / 54 | 116 / 116 |
| **SECURITY** | Security Analyst, Compliance Officer | 30 / 54 | 97 / 116 |
| **STAFF** | Librarian, Archivist, Cataloger, Editor, Moderator, Curator, Acquisitions, Licensing, Billing, Support | 44 / 54 | 101 / 116 |
| **USER** | Reader, Student, Faculty, Researcher, Guest | 23 / 54 | 0 / 116 |

## 3. Summary Table of All 54 Report Buttons

| # | Category | Button Label | Allowed Roles | Scoped | Live Rows | Columns |
|---|---|---|---|---|---|---|
| 1 | My Account | **My Profile & Role** | USER, STAFF, SECURITY, ADMIN | User (`User_ID`) | 1 | 7 |
| 2 | My Account | **My Loans** | USER, STAFF, SECURITY, ADMIN | User (`User_ID`) | 2 | 10 |
| 3 | My Account | **My Holds** | USER, STAFF, SECURITY, ADMIN | User (`User_ID`) | 1 | 9 |
| 4 | My Account | **My Downloads** | USER, STAFF, SECURITY, ADMIN | User (`User_ID`) | 2 | 9 |
| 5 | My Account | **My Bookmarks** | USER, STAFF, SECURITY, ADMIN | User (`User_ID`) | 1 | 9 |
| 6 | My Account | **My Notifications** | USER, STAFF, SECURITY, ADMIN | User (`User_ID`) | 1 | 9 |
| 7 | My Account | **My Subscriptions & Invoices** | USER, STAFF, SECURITY, ADMIN | User (`User_ID`) | 1 | 12 |
| 8 | Catalog & Resources | **Top Resources with Most Authors** | USER, STAFF, SECURITY, ADMIN | Global | 10 | 6 |
| 9 | Catalog & Resources | **Authors List (Full Name)** | USER, STAFF, SECURITY, ADMIN | Global | 20 | 5 |
| 10 | Catalog & Resources | **Authors by Resource Count** | USER, STAFF, SECURITY, ADMIN | Global | 20 | 6 |
| 11 | Catalog & Resources | **Resources, Publishers & Categories** | USER, STAFF, SECURITY, ADMIN | Global | 20 | 8 |
| 12 | Catalog & Resources | **Available Resources After 2015** | USER, STAFF, SECURITY, ADMIN | Global | 8 | 8 |
| 13 | Catalog & Resources | **Resource Count per Category** | USER, STAFF, SECURITY, ADMIN | Global | 20 | 5 |
| 14 | Catalog & Resources | **Languages in the Library** | USER, STAFF, SECURITY, ADMIN | Global | 20 | 5 |
| 15 | Catalog & Resources | **Chapters per Resource** | USER, STAFF, SECURITY, ADMIN | Global | 20 | 6 |
| 16 | Catalog & Resources | **Series by Resource Count** | USER, STAFF, SECURITY, ADMIN | Global | 20 | 6 |
| 17 | Catalog & Resources | **Publishers by Resource Count** | USER, STAFF, SECURITY, ADMIN | Global | 20 | 8 |
| 18 | Reader Engagement & Reviews | **Highest-Rated Resources** | USER, STAFF, SECURITY, ADMIN | Global | 8 | 7 |
| 19 | Reader Engagement & Reviews | **Most Downloaded Resources** | USER, STAFF, SECURITY, ADMIN | Global | 10 | 7 |
| 20 | Reader Engagement & Reviews | **Most Favorited Resources** | USER, STAFF, SECURITY, ADMIN | Global | 10 | 6 |
| 21 | Reader Engagement & Reviews | **Public Reading Lists** | USER, STAFF, SECURITY, ADMIN | Global | 20 | 7 |
| 22 | Reader Engagement & Reviews | **Downloads Grouped by User** | STAFF, ADMIN | Global | 20 | 7 |
| 23 | Reader Engagement & Reviews | **Reading Sessions by User** | STAFF, ADMIN | Global | 20 | 7 |
| 24 | Reader Engagement & Reviews | **Bookmarks Grouped by User** | STAFF, ADMIN | Global | 20 | 7 |
| 25 | Reader Engagement & Reviews | **Annotations Grouped by User** | STAFF, ADMIN | Global | 20 | 7 |
| 26 | Reader Engagement & Reviews | **Search Queries by User** | STAFF, ADMIN | Global | 20 | 7 |
| 27 | Reader Engagement & Reviews | **Reading Goals by User** | STAFF, ADMIN | Global | 20 | 8 |
| 28 | Reader Engagement & Reviews | **Top Users by Achievements** | STAFF, ADMIN | Global | 10 | 6 |
| 29 | Users, Roles & Institutions | **Active Users & Roles** | ADMIN | Global | 19 | 9 |
| 30 | Users, Roles & Institutions | **Role Permissions** | ADMIN | Global | 20 | 6 |
| 31 | Users, Roles & Institutions | **Notifications by User** | ADMIN | Global | 20 | 7 |
| 32 | Users, Roles & Institutions | **Institutions by Country** | USER, STAFF, SECURITY, ADMIN | Global | 10 | 5 |
| 33 | Loans, Requests & Holds | **Active Loans (Not Returned)** | STAFF, ADMIN | Global | 7 | 10 |
| 34 | Loans, Requests & Holds | **Top 15 Users by Loans** | STAFF, ADMIN | Global | 15 | 7 |
| 35 | Loans, Requests & Holds | **Resources with Most Loans** | STAFF, SECURITY, ADMIN | Global | 20 | 8 |
| 36 | Loans, Requests & Holds | **Resource Files with Most Loans** | STAFF, ADMIN | Global | 20 | 7 |
| 37 | Loans, Requests & Holds | **Holds by User** | STAFF, ADMIN | Global | 20 | 7 |
| 38 | Loans, Requests & Holds | **Pending Resource Requests** | STAFF, ADMIN | Global | 6 | 9 |
| 39 | Subscriptions, Billing & Licensing | **Revenue by Payment Method** | STAFF, ADMIN | Global | 2 | 7 |
| 40 | Subscriptions, Billing & Licensing | **Subscription Plan Revenue** | STAFF, ADMIN | Global | 20 | 8 |
| 41 | Subscriptions, Billing & Licensing | **Plans with Highest Promo Discount** | USER, STAFF, SECURITY, ADMIN | Global | 20 | 7 |
| 42 | Subscriptions, Billing & Licensing | **Subscriptions by User** | ADMIN | Global | 20 | 8 |
| 43 | Subscriptions, Billing & Licensing | **Invoices by User** | ADMIN | Global | 20 | 9 |
| 44 | Subscriptions, Billing & Licensing | **Payments by User** | ADMIN | Global | 20 | 9 |
| 45 | Subscriptions, Billing & Licensing | **Users with Most Refunds** | ADMIN | Global | 20 | 8 |
| 46 | Subscriptions, Billing & Licensing | **Refund Summary by Status** | STAFF, ADMIN | Global | 2 | 6 |
| 47 | Subscriptions, Billing & Licensing | **License with Most Users** | STAFF, ADMIN | Global | 20 | 7 |
| 48 | Subscriptions, Billing & Licensing | **License Agreements Summary** | STAFF, ADMIN | Global | 20 | 8 |
| 49 | Preservation, Storage & Rights | **Open Takedown Requests** | STAFF, SECURITY, ADMIN | Global | 10 | 9 |
| 50 | Preservation, Storage & Rights | **Preservation Copies by Region** | STAFF, SECURITY, ADMIN | Global | 15 | 6 |
| 51 | Preservation, Storage & Rights | **Storage Usage by File Format** | STAFF, SECURITY, ADMIN | Global | 20 | 9 |
| 52 | Security & Incident Response | **Open Incidents by Severity** | SECURITY, ADMIN | Global | 4 | 6 |
| 53 | Security & Incident Response | **Unpatched High/Critical CVEs** | SECURITY, ADMIN | Global | 2 | 9 |
| 54 | Security & Incident Response | **Analyst Workload (Hours)** | SECURITY, ADMIN | Global | 20 | 9 |

## 4. Detailed Queries (Grouped by Category)

### My Account

#### 1. My Profile & Role
- **Description:** Displays your account profile, role, institution, phones, and assigned permissions.
- **Buttons:** `▶ My Profile & Role` (runs report + CSV/Print) · `SQL` (shows query at bottom-right)
- **Endpoint:** `GET /api/query/my-profile` · **CSV:** `GET /api/query/my-profile/csv`
- **Allowed Tiers:** `USER, STAFF, SECURITY, ADMIN`
- **Parameter:** `%s` = logged-in user's `User_ID` *(row count tested with `User_ID = 1`)*
- **Live Result:** `1` rows × `7` columns

```sql
SELECT u.User_ID, CONCAT(u.First_Name, ' ', u.Last_Name) AS Full_Name,
       u.Email, u.Registration_Date, u.Account_Status, r.Role_Name,
       GROUP_CONCAT(DISTINCT p.Permission_Name ORDER BY p.Permission_Name SEPARATOR ', ') AS Permissions
FROM USER u
JOIN ROLE r ON u.Role_ID = r.Role_ID
LEFT JOIN Role_Permission hp ON r.Role_ID = hp.Role_ID
LEFT JOIN PERMISSION p ON hp.Permission_ID = p.Permission_ID
WHERE u.User_ID = %s
GROUP BY u.User_ID, u.First_Name, u.Last_Name, u.Email, u.Registration_Date, u.Account_Status, r.Role_Name;
```

#### 2. My Loans
- **Description:** Shows resources you borrowed with agreement status, access level, and categories.
- **Buttons:** `▶ My Loans` (runs report + CSV/Print) · `SQL` (shows query at bottom-right)
- **Endpoint:** `GET /api/query/my-loans` · **CSV:** `GET /api/query/my-loans/csv`
- **Allowed Tiers:** `USER, STAFF, SECURITY, ADMIN`
- **Parameter:** `%s` = logged-in user's `User_ID` *(row count tested with `User_ID = 1`)*
- **Live Result:** `2` rows × `10` columns

```sql
SELECT l.Loan_ID, CONCAT(u.First_Name, ' ', u.Last_Name) AS Borrower,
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
ORDER BY l.Issue_Date DESC;
```

#### 3. My Holds
- **Description:** Shows holds placed under your account with resource status, access level, and languages.
- **Buttons:** `▶ My Holds` (runs report + CSV/Print) · `SQL` (shows query at bottom-right)
- **Endpoint:** `GET /api/query/my-holds` · **CSV:** `GET /api/query/my-holds/csv`
- **Allowed Tiers:** `USER, STAFF, SECURITY, ADMIN`
- **Parameter:** `%s` = logged-in user's `User_ID` *(row count tested with `User_ID = 1`)*
- **Live Result:** `1` rows × `9` columns

```sql
SELECT h.Hold_ID, CONCAT(u.First_Name, ' ', u.Last_Name) AS Full_Name,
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
ORDER BY h.Placed_At DESC;
```

#### 4. My Downloads
- **Description:** Lists resources you downloaded with file format, size, and subscription plan used.
- **Buttons:** `▶ My Downloads` (runs report + CSV/Print) · `SQL` (shows query at bottom-right)
- **Endpoint:** `GET /api/query/my-downloads` · **CSV:** `GET /api/query/my-downloads/csv`
- **Allowed Tiers:** `USER, STAFF, SECURITY, ADMIN`
- **Parameter:** `%s` = logged-in user's `User_ID` *(row count tested with `User_ID = 1`)*
- **Live Result:** `2` rows × `9` columns

```sql
SELECT d.Download_ID, CONCAT(u.First_Name, ' ', u.Last_Name) AS Full_Name,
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
ORDER BY d.Downloaded_At DESC;
```

#### 5. My Bookmarks
- **Description:** Lists bookmarks saved under your account with file format, resource title, and chapters.
- **Buttons:** `▶ My Bookmarks` (runs report + CSV/Print) · `SQL` (shows query at bottom-right)
- **Endpoint:** `GET /api/query/my-bookmarks` · **CSV:** `GET /api/query/my-bookmarks/csv`
- **Allowed Tiers:** `USER, STAFF, SECURITY, ADMIN`
- **Parameter:** `%s` = logged-in user's `User_ID` *(row count tested with `User_ID = 1`)*
- **Live Result:** `1` rows × `9` columns

```sql
SELECT b.Bookmark_ID, CONCAT(u.First_Name, ' ', u.Last_Name) AS Full_Name,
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
ORDER BY b.Created_At DESC;
```

#### 6. My Notifications
- **Description:** Shows notifications sent to you along with your role and enabled notification channels.
- **Buttons:** `▶ My Notifications` (runs report + CSV/Print) · `SQL` (shows query at bottom-right)
- **Endpoint:** `GET /api/query/my-notifications` · **CSV:** `GET /api/query/my-notifications/csv`
- **Allowed Tiers:** `USER, STAFF, SECURITY, ADMIN`
- **Parameter:** `%s` = logged-in user's `User_ID` *(row count tested with `User_ID = 1`)*
- **Live Result:** `1` rows × `9` columns

```sql
SELECT n.Notification_ID, CONCAT(u.First_Name, ' ', u.Last_Name) AS Full_Name,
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
ORDER BY n.Created_At DESC;
```

#### 7. My Subscriptions & Invoices
- **Description:** Shows your subscriptions, plan details, invoices, payments, and redeemed promos.
- **Buttons:** `▶ My Subscriptions & Invoices` (runs report + CSV/Print) · `SQL` (shows query at bottom-right)
- **Endpoint:** `GET /api/query/my-subscriptions` · **CSV:** `GET /api/query/my-subscriptions/csv`
- **Allowed Tiers:** `USER, STAFF, SECURITY, ADMIN`
- **Parameter:** `%s` = logged-in user's `User_ID` *(row count tested with `User_ID = 1`)*
- **Live Result:** `1` rows × `12` columns

```sql
SELECT s.Subscription_ID, CONCAT(u.First_Name, ' ', u.Last_Name) AS Full_Name,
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
ORDER BY s.Start_Date DESC;
```

### Catalog & Resources

#### 8. Top Resources with Most Authors
- **Description:** Top 10 resources ranked by author count with full author list, publisher, and category.
- **Buttons:** `▶ Top Resources with Most Authors` (runs report + CSV/Print) · `SQL` (shows query at bottom-right)
- **Endpoint:** `GET /api/query/top-resources-authors` · **CSV:** `GET /api/query/top-resources-authors/csv`
- **Allowed Tiers:** `USER, STAFF, SECURITY, ADMIN`
- **Live Result:** `10` rows × `6` columns

```sql
SELECT r.Resource_ID, r.Title, r.Resource_Type, p.Name AS Publisher,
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
LIMIT 10;
```

#### 9. Authors List (Full Name)
- **Description:** Unique authors with full name, nationality, resource count, and contributed titles.
- **Buttons:** `▶ Authors List (Full Name)` (runs report + CSV/Print) · `SQL` (shows query at bottom-right)
- **Endpoint:** `GET /api/query/authors-list` · **CSV:** `GET /api/query/authors-list/csv`
- **Allowed Tiers:** `USER, STAFF, SECURITY, ADMIN`
- **Live Result:** `20` rows × `5` columns

```sql
SELECT DISTINCT a.Author_ID, CONCAT(a.First_Name, ' ', a.Last_Name) AS Full_Name,
       a.Nationality, COUNT(DISTINCT c.Resource_ID) AS Resource_Count,
       GROUP_CONCAT(DISTINCT r.Title ORDER BY r.Title SEPARATOR ', ') AS Titles
FROM AUTHOR a
LEFT JOIN Resource_Author c ON a.Author_ID = c.Author_ID
LEFT JOIN RESOURCE r ON c.Resource_ID = r.Resource_ID
GROUP BY a.Author_ID, a.First_Name, a.Last_Name, a.Nationality
ORDER BY Full_Name;
```

#### 10. Authors by Resource Count
- **Description:** Counts contributed resources per author with roles, titles, and languages.
- **Buttons:** `▶ Authors by Resource Count` (runs report + CSV/Print) · `SQL` (shows query at bottom-right)
- **Endpoint:** `GET /api/query/authors-resource-count` · **CSV:** `GET /api/query/authors-resource-count/csv`
- **Allowed Tiers:** `USER, STAFF, SECURITY, ADMIN`
- **Live Result:** `20` rows × `6` columns

```sql
SELECT a.Author_ID, CONCAT(a.First_Name, ' ', a.Last_Name) AS Author_Name,
       a.Nationality, COUNT(DISTINCT c.Resource_ID) AS Total_Resources,
       GROUP_CONCAT(DISTINCT racr.Contribution_Role ORDER BY racr.Contribution_Role SEPARATOR ', ') AS Roles,
       GROUP_CONCAT(DISTINCT r.Title ORDER BY r.Title SEPARATOR ', ') AS Titles
FROM AUTHOR a
JOIN Resource_Author c ON a.Author_ID = c.Author_ID
LEFT JOIN Resource_Author_Contribution_Role racr ON c.Resource_ID = racr.Resource_ID AND c.Author_ID = racr.Author_ID
JOIN RESOURCE r ON c.Resource_ID = r.Resource_ID
GROUP BY a.Author_ID, a.First_Name, a.Last_Name, a.Nationality
ORDER BY Total_Resources DESC, Author_Name;
```

#### 11. Resources, Publishers & Categories
- **Description:** Displays each resource with publisher, country, categories, languages, and tags.
- **Buttons:** `▶ Resources, Publishers & Categories` (runs report + CSV/Print) · `SQL` (shows query at bottom-right)
- **Endpoint:** `GET /api/query/resources-publishers-categories` · **CSV:** `GET /api/query/resources-publishers-categories/csv`
- **Allowed Tiers:** `USER, STAFF, SECURITY, ADMIN`
- **Live Result:** `20` rows × `8` columns

```sql
SELECT r.Resource_ID, r.Title, r.Publication_Year, p.Name AS Publisher, ctry.Country,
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
ORDER BY r.Title;
```

#### 12. Available Resources After 2015
- **Description:** Available resources published after 2015 with access level, publisher, and authors.
- **Buttons:** `▶ Available Resources After 2015` (runs report + CSV/Print) · `SQL` (shows query at bottom-right)
- **Endpoint:** `GET /api/query/available-after-2015` · **CSV:** `GET /api/query/available-after-2015/csv`
- **Allowed Tiers:** `USER, STAFF, SECURITY, ADMIN`
- **Live Result:** `8` rows × `8` columns

```sql
SELECT r.Resource_ID, r.Title, r.Resource_Type, r.Publication_Year, r.Edition,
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
ORDER BY r.Publication_Year DESC, r.Title;
```

#### 13. Resource Count per Category
- **Description:** Counts resources per category alongside parent category and titles list.
- **Buttons:** `▶ Resource Count per Category` (runs report + CSV/Print) · `SQL` (shows query at bottom-right)
- **Endpoint:** `GET /api/query/resources-per-category` · **CSV:** `GET /api/query/resources-per-category/csv`
- **Allowed Tiers:** `USER, STAFF, SECURITY, ADMIN`
- **Live Result:** `20` rows × `5` columns

```sql
SELECT cat.Category_ID, cat.Category_Name, parent.Category_Name AS Parent_Category,
       COUNT(DISTINCT b.Resource_ID) AS Resource_Count,
       GROUP_CONCAT(DISTINCT r.Title ORDER BY r.Title SEPARATOR ', ') AS Sample_Titles
FROM CATEGORY cat
JOIN Resource_Category b ON cat.Category_ID = b.Category_ID
JOIN RESOURCE r ON b.Resource_ID = r.Resource_ID
LEFT JOIN CATEGORY parent ON cat.Parent_Category_ID = parent.Category_ID
GROUP BY cat.Category_ID, cat.Category_Name, parent.Category_Name
HAVING COUNT(DISTINCT b.Resource_ID) >= 1
ORDER BY Resource_Count DESC, cat.Category_Name;
```

#### 14. Languages in the Library
- **Description:** Counts resources available per language with resource types and titles.
- **Buttons:** `▶ Languages in the Library` (runs report + CSV/Print) · `SQL` (shows query at bottom-right)
- **Endpoint:** `GET /api/query/languages-library` · **CSV:** `GET /api/query/languages-library/csv`
- **Allowed Tiers:** `USER, STAFF, SECURITY, ADMIN`
- **Live Result:** `20` rows × `5` columns

```sql
SELECT l.Language_Code, l.Language_Name,
       COUNT(DISTINCT il.Resource_ID) AS Resource_Count,
       GROUP_CONCAT(DISTINCT r.Resource_Type ORDER BY r.Resource_Type SEPARATOR ', ') AS Resource_Types,
       GROUP_CONCAT(DISTINCT r.Title ORDER BY r.Title SEPARATOR ', ') AS Titles
FROM LANGUAGE l
JOIN Resource_Language il ON l.Language_Code = il.Language_Code
JOIN RESOURCE r ON il.Resource_ID = r.Resource_ID
GROUP BY l.Language_Code, l.Language_Name
ORDER BY Resource_Count DESC, l.Language_Name;
```

#### 15. Chapters per Resource
- **Description:** Counts chapters per resource with publisher, access level, and chapter titles.
- **Buttons:** `▶ Chapters per Resource` (runs report + CSV/Print) · `SQL` (shows query at bottom-right)
- **Endpoint:** `GET /api/query/chapters-per-resource` · **CSV:** `GET /api/query/chapters-per-resource/csv`
- **Allowed Tiers:** `USER, STAFF, SECURITY, ADMIN`
- **Live Result:** `20` rows × `6` columns

```sql
SELECT r.Resource_ID, r.Title, p.Name AS Publisher, al.Level_Name,
       COUNT(DISTINCT ch.Chapter_No) AS Total_Chapters,
       GROUP_CONCAT(DISTINCT ch.Chapter_Title ORDER BY ch.Chapter_No SEPARATOR ', ') AS Chapters
FROM RESOURCE r
JOIN CHAPTER ch ON r.Resource_ID = ch.Resource_ID
LEFT JOIN PUBLISHES pub ON r.Resource_ID = pub.Resource_ID
LEFT JOIN PUBLISHER p ON pub.Publisher_ID = p.Publisher_ID
LEFT JOIN ACCESS_LEVEL al ON r.Level_ID = al.Level_ID
GROUP BY r.Resource_ID, r.Title, p.Name, al.Level_Name
ORDER BY Total_Chapters DESC, r.Title;
```

#### 16. Series by Resource Count
- **Description:** Counts resources per series with ISSN, series type, and included titles.
- **Buttons:** `▶ Series by Resource Count` (runs report + CSV/Print) · `SQL` (shows query at bottom-right)
- **Endpoint:** `GET /api/query/series-resource-count` · **CSV:** `GET /api/query/series-resource-count/csv`
- **Allowed Tiers:** `USER, STAFF, SECURITY, ADMIN`
- **Live Result:** `20` rows × `6` columns

```sql
SELECT sr.Series_ID, sr.Title AS Series_Title, sr.Series_Type, sr.ISSN,
       COUNT(DISTINCT po.Resource_ID) AS Total_Resources,
       GROUP_CONCAT(DISTINCT r.Title ORDER BY r.Title SEPARATOR ', ') AS Resources
FROM SERIES sr
JOIN PART_OF po ON sr.Series_ID = po.Series_ID
JOIN RESOURCE r ON po.Resource_ID = r.Resource_ID
GROUP BY sr.Series_ID, sr.Title, sr.Series_Type, sr.ISSN
ORDER BY Total_Resources DESC, sr.Title;
```

#### 17. Publishers by Resource Count
- **Description:** Counts published resources per publisher with city, country, phones, and titles.
- **Buttons:** `▶ Publishers by Resource Count` (runs report + CSV/Print) · `SQL` (shows query at bottom-right)
- **Endpoint:** `GET /api/query/publishers-resource-count` · **CSV:** `GET /api/query/publishers-resource-count/csv`
- **Allowed Tiers:** `USER, STAFF, SECURITY, ADMIN`
- **Live Result:** `20` rows × `8` columns

```sql
SELECT p.Publisher_ID, p.Name AS Publisher_Name, p.City, c.Country, p.Email,
       COUNT(DISTINCT pub.Resource_ID) AS Total_Resources,
       GROUP_CONCAT(DISTINCT pp.Phone ORDER BY pp.Phone SEPARATOR ', ') AS Phones,
       GROUP_CONCAT(DISTINCT r.Title ORDER BY r.Title SEPARATOR ', ') AS Titles
FROM PUBLISHER p
LEFT JOIN CITY c ON p.City = c.City
JOIN PUBLISHES pub ON p.Publisher_ID = pub.Publisher_ID
JOIN RESOURCE r ON pub.Resource_ID = r.Resource_ID
LEFT JOIN PUBLISHER_PHONE pp ON p.Publisher_ID = pp.Publisher_ID
GROUP BY p.Publisher_ID, p.Name, p.City, c.Country, p.Email
ORDER BY Total_Resources DESC, p.Name;
```

### Reader Engagement & Reviews

#### 18. Highest-Rated Resources
- **Description:** Resources averaging 4+ stars with reviewers, publisher, and category details.
- **Buttons:** `▶ Highest-Rated Resources` (runs report + CSV/Print) · `SQL` (shows query at bottom-right)
- **Endpoint:** `GET /api/query/highest-rated` · **CSV:** `GET /api/query/highest-rated/csv`
- **Allowed Tiers:** `USER, STAFF, SECURITY, ADMIN`
- **Live Result:** `8` rows × `7` columns

```sql
SELECT r.Resource_ID, r.Title, p.Name AS Publisher,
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
ORDER BY Avg_Rating DESC, Review_Count DESC;
```

#### 19. Most Downloaded Resources
- **Description:** Top 10 most downloaded resources with formats, categories, and access level.
- **Buttons:** `▶ Most Downloaded Resources` (runs report + CSV/Print) · `SQL` (shows query at bottom-right)
- **Endpoint:** `GET /api/query/most-downloaded` · **CSV:** `GET /api/query/most-downloaded/csv`
- **Allowed Tiers:** `USER, STAFF, SECURITY, ADMIN`
- **Live Result:** `10` rows × `7` columns

```sql
SELECT r.Resource_ID, r.Title, r.Resource_Type, al.Level_Name,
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
LIMIT 10;
```

#### 20. Most Favorited Resources
- **Description:** Top 10 favorited resources with publisher, average rating, and categories.
- **Buttons:** `▶ Most Favorited Resources` (runs report + CSV/Print) · `SQL` (shows query at bottom-right)
- **Endpoint:** `GET /api/query/most-favorited` · **CSV:** `GET /api/query/most-favorited/csv`
- **Allowed Tiers:** `USER, STAFF, SECURITY, ADMIN`
- **Live Result:** `10` rows × `6` columns

```sql
SELECT r.Resource_ID, r.Title, p.Name AS Publisher,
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
LIMIT 10;
```

#### 21. Public Reading Lists
- **Description:** Reading lists with owner, visibility, shared user count, and included titles.
- **Buttons:** `▶ Public Reading Lists` (runs report + CSV/Print) · `SQL` (shows query at bottom-right)
- **Endpoint:** `GET /api/query/reading-lists-size` · **CSV:** `GET /api/query/reading-lists-size/csv`
- **Allowed Tiers:** `USER, STAFF, SECURITY, ADMIN`
- **Live Result:** `20` rows × `7` columns

```sql
SELECT rl.List_ID, rl.List_Name, rl.Visibility,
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
ORDER BY Total_Items DESC, rl.List_Name;
```

#### 22. Downloads Grouped by User
- **Description:** Counts downloads per user with role, email, formats, and downloaded titles.
- **Buttons:** `▶ Downloads Grouped by User` (runs report + CSV/Print) · `SQL` (shows query at bottom-right)
- **Endpoint:** `GET /api/query/downloads-by-user` · **CSV:** `GET /api/query/downloads-by-user/csv`
- **Allowed Tiers:** `STAFF, ADMIN`
- **Live Result:** `20` rows × `7` columns

```sql
SELECT u.User_ID, CONCAT(u.First_Name, ' ', u.Last_Name) AS Username,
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
ORDER BY Total_Downloads DESC, Username;
```

#### 23. Reading Sessions by User
- **Description:** Counts reading sessions per user with role, email, formats, and titles read.
- **Buttons:** `▶ Reading Sessions by User` (runs report + CSV/Print) · `SQL` (shows query at bottom-right)
- **Endpoint:** `GET /api/query/reading-sessions-by-user` · **CSV:** `GET /api/query/reading-sessions-by-user/csv`
- **Allowed Tiers:** `STAFF, ADMIN`
- **Live Result:** `20` rows × `7` columns

```sql
SELECT u.User_ID, CONCAT(u.First_Name, ' ', u.Last_Name) AS Username,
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
ORDER BY Total_Sessions DESC, Username;
```

#### 24. Bookmarks Grouped by User
- **Description:** Counts bookmarks per user with role, email, labels, and bookmarked titles.
- **Buttons:** `▶ Bookmarks Grouped by User` (runs report + CSV/Print) · `SQL` (shows query at bottom-right)
- **Endpoint:** `GET /api/query/bookmarks-by-user` · **CSV:** `GET /api/query/bookmarks-by-user/csv`
- **Allowed Tiers:** `STAFF, ADMIN`
- **Live Result:** `20` rows × `7` columns

```sql
SELECT u.User_ID, CONCAT(u.First_Name, ' ', u.Last_Name) AS Username,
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
ORDER BY Total_Bookmarks DESC, Username;
```

#### 25. Annotations Grouped by User
- **Description:** Counts highlights and annotations per user with colors used and titles.
- **Buttons:** `▶ Annotations Grouped by User` (runs report + CSV/Print) · `SQL` (shows query at bottom-right)
- **Endpoint:** `GET /api/query/annotations-by-user` · **CSV:** `GET /api/query/annotations-by-user/csv`
- **Allowed Tiers:** `STAFF, ADMIN`
- **Live Result:** `20` rows × `7` columns

```sql
SELECT u.User_ID, CONCAT(u.First_Name, ' ', u.Last_Name) AS Username,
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
ORDER BY Total_Annotations DESC, Username;
```

#### 26. Search Queries by User
- **Description:** Counts searches and average result count per user with terms searched.
- **Buttons:** `▶ Search Queries by User` (runs report + CSV/Print) · `SQL` (shows query at bottom-right)
- **Endpoint:** `GET /api/query/search-queries-by-user` · **CSV:** `GET /api/query/search-queries-by-user/csv`
- **Allowed Tiers:** `STAFF, ADMIN`
- **Live Result:** `20` rows × `7` columns

```sql
SELECT u.User_ID, CONCAT(u.First_Name, ' ', u.Last_Name) AS Full_Name,
       u.Email, ro.Role_Name,
       COUNT(DISTINCT sq.Query_ID) AS Total_Searches,
       ROUND(AVG(sq.Result_Count), 2) AS Avg_Results,
       GROUP_CONCAT(DISTINCT sq.Search_Text ORDER BY sq.Searched_At DESC SEPARATOR ', ') AS Search_Terms
FROM USER u
JOIN ROLE ro ON u.Role_ID = ro.Role_ID
JOIN SEARCH_QUERY sq ON u.User_ID = sq.User_ID
GROUP BY u.User_ID, u.First_Name, u.Last_Name, u.Email, ro.Role_Name
ORDER BY Total_Searches DESC, Full_Name;
```

#### 27. Reading Goals by User
- **Description:** Totals reading goals, target pages, and target books per user with goal titles.
- **Buttons:** `▶ Reading Goals by User` (runs report + CSV/Print) · `SQL` (shows query at bottom-right)
- **Endpoint:** `GET /api/query/reading-goals-by-user` · **CSV:** `GET /api/query/reading-goals-by-user/csv`
- **Allowed Tiers:** `STAFF, ADMIN`
- **Live Result:** `20` rows × `8` columns

```sql
SELECT u.User_ID, CONCAT(u.First_Name, ' ', u.Last_Name) AS Full_Name,
       u.Email, ro.Role_Name,
       COUNT(DISTINCT rg.Goal_ID) AS Total_Goals,
       SUM(rg.Target_Pages) AS Total_Target_Pages,
       SUM(rg.Target_Books) AS Total_Target_Books,
       GROUP_CONCAT(DISTINCT rg.Goal_Title ORDER BY rg.Goal_Title SEPARATOR ', ') AS Goal_Titles
FROM USER u
JOIN ROLE ro ON u.Role_ID = ro.Role_ID
JOIN READING_GOAL rg ON u.User_ID = rg.User_ID
GROUP BY u.User_ID, u.First_Name, u.Last_Name, u.Email, ro.Role_Name
ORDER BY Total_Goals DESC, Total_Target_Pages DESC;
```

#### 28. Top Users by Achievements
- **Description:** Top 10 users by achievement count with role, institution, and earned badges.
- **Buttons:** `▶ Top Users by Achievements` (runs report + CSV/Print) · `SQL` (shows query at bottom-right)
- **Endpoint:** `GET /api/query/top-users-achievements` · **CSV:** `GET /api/query/top-users-achievements/csv`
- **Allowed Tiers:** `STAFF, ADMIN`
- **Live Result:** `10` rows × `6` columns

```sql
SELECT u.User_ID, CONCAT(u.First_Name, ' ', u.Last_Name) AS User_Name,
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
LIMIT 10;
```

### Users, Roles & Institutions

#### 29. Active Users & Roles
- **Description:** Active users with role, institution, department, phone numbers, and permissions.
- **Buttons:** `▶ Active Users & Roles` (runs report + CSV/Print) · `SQL` (shows query at bottom-right)
- **Endpoint:** `GET /api/query/active-users-roles` · **CSV:** `GET /api/query/active-users-roles/csv`
- **Allowed Tiers:** `ADMIN`
- **Live Result:** `19` rows × `9` columns

```sql
SELECT u.User_ID, CONCAT(u.First_Name, ' ', u.Last_Name) AS User_Name,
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
ORDER BY ro.Role_Name, User_Name;
```

#### 30. Role Permissions
- **Description:** Lists each role with user count, assigned permission count, and permission list.
- **Buttons:** `▶ Role Permissions` (runs report + CSV/Print) · `SQL` (shows query at bottom-right)
- **Endpoint:** `GET /api/query/role-permissions` · **CSV:** `GET /api/query/role-permissions/csv`
- **Allowed Tiers:** `ADMIN`
- **Live Result:** `20` rows × `6` columns

```sql
SELECT ro.Role_ID, ro.Role_Name, ro.Description,
       COUNT(DISTINCT u.User_ID) AS User_Count,
       COUNT(DISTINCT hp.Permission_ID) AS Permission_Count,
       GROUP_CONCAT(DISTINCT p.Permission_Name ORDER BY p.Permission_Name SEPARATOR ', ') AS Permissions
FROM ROLE ro
LEFT JOIN USER u ON ro.Role_ID = u.Role_ID
LEFT JOIN Role_Permission hp ON ro.Role_ID = hp.Role_ID
LEFT JOIN PERMISSION p ON hp.Permission_ID = p.Permission_ID
GROUP BY ro.Role_ID, ro.Role_Name, ro.Description
ORDER BY ro.Role_ID;
```

#### 31. Notifications by User
- **Description:** Counts notifications per user with role, email, types, and enabled channels.
- **Buttons:** `▶ Notifications by User` (runs report + CSV/Print) · `SQL` (shows query at bottom-right)
- **Endpoint:** `GET /api/query/notifications-by-user` · **CSV:** `GET /api/query/notifications-by-user/csv`
- **Allowed Tiers:** `ADMIN`
- **Live Result:** `20` rows × `7` columns

```sql
SELECT u.User_ID, CONCAT(u.First_Name, ' ', u.Last_Name) AS Full_Name,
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
ORDER BY Total_Notifications DESC, Full_Name;
```

#### 32. Institutions by Country
- **Description:** Counts institutions per country with cities, institution names, and member count.
- **Buttons:** `▶ Institutions by Country` (runs report + CSV/Print) · `SQL` (shows query at bottom-right)
- **Endpoint:** `GET /api/query/institutions-by-country` · **CSV:** `GET /api/query/institutions-by-country/csv`
- **Allowed Tiers:** `USER, STAFF, SECURITY, ADMIN`
- **Live Result:** `10` rows × `5` columns

```sql
SELECT c.Country,
       COUNT(DISTINCT i.Institution_ID) AS Institution_Count,
       COUNT(DISTINCT mo.User_ID) AS Member_Count,
       GROUP_CONCAT(DISTINCT c.City ORDER BY c.City SEPARATOR ', ') AS Cities,
       GROUP_CONCAT(DISTINCT i.Name ORDER BY i.Name SEPARATOR ', ') AS Institutions
FROM INSTITUTION i
JOIN CITY c ON i.City = c.City
LEFT JOIN MEMBER_OF mo ON i.Institution_ID = mo.Institution_ID
GROUP BY c.Country
HAVING COUNT(DISTINCT i.Institution_ID) >= 1
ORDER BY Institution_Count DESC, c.Country;
```

### Loans, Requests & Holds

#### 33. Active Loans (Not Returned)
- **Description:** Unreturned loans with borrower contact, role, resource details, and agreement status.
- **Buttons:** `▶ Active Loans (Not Returned)` (runs report + CSV/Print) · `SQL` (shows query at bottom-right)
- **Endpoint:** `GET /api/query/active-loans` · **CSV:** `GET /api/query/active-loans/csv`
- **Allowed Tiers:** `STAFF, ADMIN`
- **Live Result:** `7` rows × `10` columns

```sql
SELECT l.Loan_ID, CONCAT(u.First_Name, ' ', u.Last_Name) AS Borrower,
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
ORDER BY l.Due_Date, Borrower;
```

#### 34. Top 15 Users by Loans
- **Description:** Top 15 borrowers with role, institution, total loans, and borrowed titles.
- **Buttons:** `▶ Top 15 Users by Loans` (runs report + CSV/Print) · `SQL` (shows query at bottom-right)
- **Endpoint:** `GET /api/query/top-15-loans-users` · **CSV:** `GET /api/query/top-15-loans-users/csv`
- **Allowed Tiers:** `STAFF, ADMIN`
- **Live Result:** `15` rows × `7` columns

```sql
SELECT u.User_ID, CONCAT(u.First_Name, ' ', u.Last_Name) AS Full_Name,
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
LIMIT 15;
```

#### 35. Resources with Most Loans
- **Description:** Counts loans per resource with publisher, access level, categories, and borrowers.
- **Buttons:** `▶ Resources with Most Loans` (runs report + CSV/Print) · `SQL` (shows query at bottom-right)
- **Endpoint:** `GET /api/query/resources-most-loans` · **CSV:** `GET /api/query/resources-most-loans/csv`
- **Allowed Tiers:** `STAFF, SECURITY, ADMIN`
- **Live Result:** `20` rows × `8` columns

```sql
SELECT r.Resource_ID, r.Title, r.Resource_Type, p.Name AS Publisher, al.Level_Name,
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
ORDER BY Total_Loans DESC, r.Title;
```

#### 36. Resource Files with Most Loans
- **Description:** Counts loans linked to each resource file with format, size, and storage regions.
- **Buttons:** `▶ Resource Files with Most Loans` (runs report + CSV/Print) · `SQL` (shows query at bottom-right)
- **Endpoint:** `GET /api/query/resource-files-most-loans` · **CSV:** `GET /api/query/resource-files-most-loans/csv`
- **Allowed Tiers:** `STAFF, ADMIN`
- **Live Result:** `20` rows × `7` columns

```sql
SELECT rf.Resource_ID, rf.File_No, r.Title, ff.Format_Name, rf.File_Size,
       COUNT(DISTINCT l.Loan_ID) AS Total_Loans,
       GROUP_CONCAT(DISTINCT sl.Region ORDER BY sl.Region SEPARATOR ', ') AS Storage_Regions
FROM RESOURCE_FILE rf
JOIN RESOURCE r ON rf.Resource_ID = r.Resource_ID
JOIN LOAN l ON rf.Resource_ID = l.Resource_ID
LEFT JOIN FILE_FORMAT ff ON rf.Format_ID = ff.Format_ID
LEFT JOIN RESOURCE_COPY rc ON rf.Resource_ID = rc.Resource_ID AND rf.File_No = rc.File_No
LEFT JOIN STORAGE_LOCATION sl ON rc.Location_ID = sl.Location_ID
GROUP BY rf.Resource_ID, rf.File_No, r.Title, ff.Format_Name, rf.File_Size
ORDER BY Total_Loans DESC, r.Title;
```

#### 37. Holds by User
- **Description:** Counts holds per user with role, email, hold statuses, and requested titles.
- **Buttons:** `▶ Holds by User` (runs report + CSV/Print) · `SQL` (shows query at bottom-right)
- **Endpoint:** `GET /api/query/holds-by-user` · **CSV:** `GET /api/query/holds-by-user/csv`
- **Allowed Tiers:** `STAFF, ADMIN`
- **Live Result:** `20` rows × `7` columns

```sql
SELECT u.User_ID, CONCAT(u.First_Name, ' ', u.Last_Name) AS Full_Name,
       u.Email, ro.Role_Name,
       COUNT(DISTINCT h.Hold_ID) AS Total_Holds,
       GROUP_CONCAT(DISTINCT h.Hold_Status ORDER BY h.Hold_Status SEPARATOR ', ') AS Statuses,
       GROUP_CONCAT(DISTINCT r.Title ORDER BY r.Title SEPARATOR ', ') AS Held_Titles
FROM USER u
JOIN ROLE ro ON u.Role_ID = ro.Role_ID
JOIN HOLD h ON u.User_ID = h.User_ID
JOIN RESOURCE r ON h.Resource_ID = r.Resource_ID
GROUP BY u.User_ID, u.First_Name, u.Last_Name, u.Email, ro.Role_Name
ORDER BY Total_Holds DESC, Full_Name;
```

#### 38. Pending Resource Requests
- **Description:** Pending requests with requester role, assigned handler, and linked fulfilled titles.
- **Buttons:** `▶ Pending Resource Requests` (runs report + CSV/Print) · `SQL` (shows query at bottom-right)
- **Endpoint:** `GET /api/query/pending-requests` · **CSV:** `GET /api/query/pending-requests/csv`
- **Allowed Tiers:** `STAFF, ADMIN`
- **Live Result:** `6` rows × `9` columns

```sql
SELECT rr.Request_ID, CONCAT(u.First_Name, ' ', u.Last_Name) AS Requested_By,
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
ORDER BY rr.Requested_At;
```

### Subscriptions, Billing & Licensing

#### 39. Revenue by Payment Method
- **Description:** Paid revenue per payment method with invoice count, currency, and average payment.
- **Buttons:** `▶ Revenue by Payment Method` (runs report + CSV/Print) · `SQL` (shows query at bottom-right)
- **Endpoint:** `GET /api/query/revenue-by-method` · **CSV:** `GET /api/query/revenue-by-method/csv`
- **Allowed Tiers:** `STAFF, ADMIN`
- **Live Result:** `2` rows × `7` columns

```sql
SELECT p.Method, i.Currency,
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
ORDER BY Total_Revenue DESC;
```

#### 40. Subscription Plan Revenue
- **Description:** Subscribers and revenue per plan with seat limit, access level, and promo codes.
- **Buttons:** `▶ Subscription Plan Revenue` (runs report + CSV/Print) · `SQL` (shows query at bottom-right)
- **Endpoint:** `GET /api/query/plan-revenue` · **CSV:** `GET /api/query/plan-revenue/csv`
- **Allowed Tiers:** `STAFF, ADMIN`
- **Live Result:** `20` rows × `8` columns

```sql
SELECT sp.Plan_ID, sp.Plan_Name, sp.Plan_Type, pt.Max_Seats, al.Level_Name,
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
ORDER BY Total_Value DESC, sp.Plan_Name;
```

#### 41. Plans with Highest Promo Discount
- **Description:** Maximum promo discount per plan with seat count, access level, and promo codes.
- **Buttons:** `▶ Plans with Highest Promo Discount` (runs report + CSV/Print) · `SQL` (shows query at bottom-right)
- **Endpoint:** `GET /api/query/plan-highest-promo` · **CSV:** `GET /api/query/plan-highest-promo/csv`
- **Allowed Tiers:** `USER, STAFF, SECURITY, ADMIN`
- **Live Result:** `20` rows × `7` columns

```sql
SELECT sp.Plan_ID, sp.Plan_Name, sp.Price, pt.Max_Seats, al.Level_Name,
       MAX(pc.Discount_Percent) AS Highest_Discount,
       GROUP_CONCAT(DISTINCT pc.Code ORDER BY pc.Code SEPARATOR ', ') AS Promo_Codes
FROM SUBSCRIPTION_PLAN sp
JOIN Promo_Plan ap ON sp.Plan_ID = ap.Plan_ID
JOIN PROMO_CODE pc ON ap.Promo_ID = pc.Promo_ID
LEFT JOIN PLAN_TYPE pt ON sp.Plan_Type = pt.Plan_Type
LEFT JOIN ACCESS_LEVEL al ON sp.Level_ID = al.Level_ID
GROUP BY sp.Plan_ID, sp.Plan_Name, sp.Price, pt.Max_Seats, al.Level_Name
ORDER BY Highest_Discount DESC, sp.Plan_Name;
```

#### 42. Subscriptions by User
- **Description:** Totals subscriptions and value per user with role, plans, and redeemed promo codes.
- **Buttons:** `▶ Subscriptions by User` (runs report + CSV/Print) · `SQL` (shows query at bottom-right)
- **Endpoint:** `GET /api/query/subscriptions-by-user` · **CSV:** `GET /api/query/subscriptions-by-user/csv`
- **Allowed Tiers:** `ADMIN`
- **Live Result:** `20` rows × `8` columns

```sql
SELECT u.User_ID, CONCAT(u.First_Name, ' ', u.Last_Name) AS Full_Name,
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
ORDER BY Total_Subscriptions DESC, Total_Subscription_Value DESC;
```

#### 43. Invoices by User
- **Description:** Invoice totals and highest invoice per user with role, currency, and invoice numbers.
- **Buttons:** `▶ Invoices by User` (runs report + CSV/Print) · `SQL` (shows query at bottom-right)
- **Endpoint:** `GET /api/query/invoices-by-user` · **CSV:** `GET /api/query/invoices-by-user/csv`
- **Allowed Tiers:** `ADMIN`
- **Live Result:** `20` rows × `9` columns

```sql
SELECT u.User_ID, CONCAT(u.First_Name, ' ', u.Last_Name) AS Full_Name,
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
ORDER BY Total_Billed DESC, Full_Name;
```

#### 44. Payments by User
- **Description:** Payment totals and averages per user with role, payment methods, and statuses.
- **Buttons:** `▶ Payments by User` (runs report + CSV/Print) · `SQL` (shows query at bottom-right)
- **Endpoint:** `GET /api/query/payments-by-user` · **CSV:** `GET /api/query/payments-by-user/csv`
- **Allowed Tiers:** `ADMIN`
- **Live Result:** `20` rows × `9` columns

```sql
SELECT u.User_ID, CONCAT(u.First_Name, ' ', u.Last_Name) AS Full_Name,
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
ORDER BY Total_Paid DESC, Full_Name;
```

#### 45. Users with Most Refunds
- **Description:** Refund counts and totals per user across subscriptions, invoices, and payments.
- **Buttons:** `▶ Users with Most Refunds` (runs report + CSV/Print) · `SQL` (shows query at bottom-right)
- **Endpoint:** `GET /api/query/users-most-refunds` · **CSV:** `GET /api/query/users-most-refunds/csv`
- **Allowed Tiers:** `ADMIN`
- **Live Result:** `20` rows × `8` columns

```sql
SELECT u.User_ID, CONCAT(u.First_Name, ' ', u.Last_Name) AS Full_Name,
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
ORDER BY Total_Refunds DESC, Total_Refund_Amount DESC;
```

#### 46. Refund Summary by Status
- **Description:** Refund totals per status with payment methods, currencies, and average amount.
- **Buttons:** `▶ Refund Summary by Status` (runs report + CSV/Print) · `SQL` (shows query at bottom-right)
- **Endpoint:** `GET /api/query/refund-summary` · **CSV:** `GET /api/query/refund-summary/csv`
- **Allowed Tiers:** `STAFF, ADMIN`
- **Live Result:** `2` rows × `6` columns

```sql
SELECT rf.Refund_Status, i.Currency,
       COUNT(DISTINCT rf.Refund_ID) AS Refund_Count,
       SUM(rf.Refund_Amount) AS Total_Refunded,
       ROUND(AVG(rf.Refund_Amount), 2) AS Avg_Refund,
       GROUP_CONCAT(DISTINCT p.Method ORDER BY p.Method SEPARATOR ', ') AS Payment_Methods
FROM REFUND rf
JOIN PAYMENT p ON rf.Payment_ID = p.Payment_ID
JOIN INVOICE i ON p.Invoice_ID = i.Invoice_ID
GROUP BY rf.Refund_Status, i.Currency
ORDER BY Total_Refunded DESC;
```

#### 47. License with Most Users
- **Description:** Distinct borrowers per license with license type, terms, and rights holders.
- **Buttons:** `▶ License with Most Users` (runs report + CSV/Print) · `SQL` (shows query at bottom-right)
- **Endpoint:** `GET /api/query/license-most-users` · **CSV:** `GET /api/query/license-most-users/csv`
- **Allowed Tiers:** `STAFF, ADMIN`
- **Live Result:** `20` rows × `7` columns

```sql
SELECT li.License_ID, li.License_Name, li.License_Type, lt.Terms,
       COUNT(DISTINCT l.User_ID) AS Total_Users,
       COUNT(DISTINCT la.Agreement_ID) AS Agreement_Count,
       GROUP_CONCAT(DISTINCT rh.Holder_Name ORDER BY rh.Holder_Name SEPARATOR ', ') AS Rights_Holders
FROM LICENSE li
JOIN LICENSE_TYPE lt ON li.License_Type = lt.License_Type
JOIN LICENSE_AGREEMENT la ON li.License_ID = la.License_ID
JOIN LOAN l ON la.Agreement_ID = l.Agreement_ID
LEFT JOIN RIGHTS_HOLDER rh ON la.Holder_ID = rh.Holder_ID
GROUP BY li.License_ID, li.License_Name, li.License_Type, lt.Terms
ORDER BY Total_Users DESC, li.License_Name;
```

#### 48. License Agreements Summary
- **Description:** Covered resources and loans per agreement with rights holder, license, and titles.
- **Buttons:** `▶ License Agreements Summary` (runs report + CSV/Print) · `SQL` (shows query at bottom-right)
- **Endpoint:** `GET /api/query/license-agreements-summary` · **CSV:** `GET /api/query/license-agreements-summary/csv`
- **Allowed Tiers:** `STAFF, ADMIN`
- **Live Result:** `20` rows × `8` columns

```sql
SELECT la.Agreement_ID, la.Agreement_Status, rh.Holder_Name, li.License_Name,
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
ORDER BY Total_Loans DESC, la.Agreement_ID;
```

### Preservation, Storage & Rights

#### 49. Open Takedown Requests
- **Description:** Unresolved takedown requests with claimant, resource, raising holder, and reviewers.
- **Buttons:** `▶ Open Takedown Requests` (runs report + CSV/Print) · `SQL` (shows query at bottom-right)
- **Endpoint:** `GET /api/query/open-takedowns` · **CSV:** `GET /api/query/open-takedowns/csv`
- **Allowed Tiers:** `STAFF, SECURITY, ADMIN`
- **Live Result:** `10` rows × `9` columns

```sql
SELECT t.Takedown_ID, r.Title, cl.Claimant_Name, t.Claimant_Email,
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
ORDER BY t.Requested_At;
```

#### 50. Preservation Copies by Region
- **Description:** Resource copies grouped by region and storage type with event count and titles.
- **Buttons:** `▶ Preservation Copies by Region` (runs report + CSV/Print) · `SQL` (shows query at bottom-right)
- **Endpoint:** `GET /api/query/copies-by-region` · **CSV:** `GET /api/query/copies-by-region/csv`
- **Allowed Tiers:** `STAFF, SECURITY, ADMIN`
- **Live Result:** `15` rows × `6` columns

```sql
SELECT sl.Region, sl.Storage_Type,
       COUNT(DISTINCT rc.Copy_ID) AS Copy_Count,
       COUNT(DISTINCT pe.Event_ID) AS Preservation_Events,
       GROUP_CONCAT(DISTINCT rc.Copy_Status ORDER BY rc.Copy_Status SEPARATOR ', ') AS Statuses,
       GROUP_CONCAT(DISTINCT r.Title ORDER BY r.Title SEPARATOR ', ') AS Stored_Titles
FROM RESOURCE_COPY rc
JOIN STORAGE_LOCATION sl ON rc.Location_ID = sl.Location_ID
LEFT JOIN RESOURCE r ON rc.Resource_ID = r.Resource_ID
LEFT JOIN PRESERVATION_EVENT pe ON rc.Copy_ID = pe.Copy_ID
GROUP BY sl.Region, sl.Storage_Type
ORDER BY Copy_Count DESC, sl.Region;
```

#### 51. Storage Usage by File Format
- **Description:** File counts and total bytes per format with MIME type, preservation flag, and titles.
- **Buttons:** `▶ Storage Usage by File Format` (runs report + CSV/Print) · `SQL` (shows query at bottom-right)
- **Endpoint:** `GET /api/query/storage-by-format` · **CSV:** `GET /api/query/storage-by-format/csv`
- **Allowed Tiers:** `STAFF, SECURITY, ADMIN`
- **Live Result:** `20` rows × `9` columns

```sql
SELECT ff.Format_ID, ff.Format_Name, ff.MIME_Type, ff.Extension, ff.Is_Preservation_Format,
       COUNT(DISTINCT rf.Resource_ID) AS File_Count,
       SUM(rf.File_Size) AS Total_Bytes,
       ROUND(AVG(rf.File_Size), 0) AS Avg_Bytes,
       GROUP_CONCAT(DISTINCT r.Title ORDER BY r.Title SEPARATOR ', ') AS Sample_Titles
FROM FILE_FORMAT ff
JOIN RESOURCE_FILE rf ON ff.Format_ID = rf.Format_ID
LEFT JOIN RESOURCE r ON rf.Resource_ID = r.Resource_ID
GROUP BY ff.Format_ID, ff.Format_Name, ff.MIME_Type, ff.Extension, ff.Is_Preservation_Format
ORDER BY Total_Bytes DESC, ff.Format_Name;
```

### Security & Incident Response

#### 52. Open Incidents by Severity
- **Description:** Open incidents by severity with total impact, incident codes, linked CVEs, and analysts.
- **Buttons:** `▶ Open Incidents by Severity` (runs report + CSV/Print) · `SQL` (shows query at bottom-right)
- **Endpoint:** `GET /api/query/open-incidents-severity` · **CSV:** `GET /api/query/open-incidents-severity/csv`
- **Allowed Tiers:** `SECURITY, ADMIN`
- **Live Result:** `4` rows × `6` columns

```sql
SELECT inc.Severity,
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
ORDER BY Total_Impact DESC;
```

#### 53. Unpatched High/Critical CVEs
- **Description:** Unpatched High/Critical vulnerabilities with CVSS band, affected devices, and incidents.
- **Buttons:** `▶ Unpatched High/Critical CVEs` (runs report + CSV/Print) · `SQL` (shows query at bottom-right)
- **Endpoint:** `GET /api/query/unpatched-vulns` · **CSV:** `GET /api/query/unpatched-vulns/csv`
- **Allowed Tiers:** `SECURITY, ADMIN`
- **Live Result:** `2` rows × `9` columns

```sql
SELECT v.Vulnerability_ID, v.CVE_Code, v.Title, v.CVSS_Score, cr.Severity,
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
ORDER BY v.CVSS_Score DESC, v.CVE_Code;
```

#### 54. Analyst Workload (Hours)
- **Description:** Investigation hours per analyst with role, specialization, evidence count, and incidents.
- **Buttons:** `▶ Analyst Workload (Hours)` (runs report + CSV/Print) · `SQL` (shows query at bottom-right)
- **Endpoint:** `GET /api/query/analyst-workload` · **CSV:** `GET /api/query/analyst-workload/csv`
- **Allowed Tiers:** `SECURITY, ADMIN`
- **Live Result:** `20` rows × `9` columns

```sql
SELECT a.Analyst_ID, CONCAT(u.First_Name, ' ', u.Last_Name) AS Analyst_Name,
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
ORDER BY Total_Hours DESC, Analyst_Name;
```

## 5. Table Browser Control

- **Controls:** Dropdown (`table-select`) + **`View Report`** button
- **Endpoint:** `GET /api/table/<table_name>?limit=50` *(validated against `information_schema.tables`)*
- **Security Note:** Blocked for `USER` tier (`403`). `Password_Hash` values are masked.

## 6. Quick Updates (10) & Quick Deletes (6)

- **Quick Updates (`quick_updates.py`, `db/updates.sql`):** 10 role-gated transactional `UPDATE` actions using `syn_*` alias views and 9 `v_*` reporting views (`v_invoice_balance`, `v_invoice_discount`, `v_subscription_days_left`, `v_seats_available`, `v_plan_prices`, `v_session_length`, `v_resource_rating`, `v_takedown_age`, `v_incident_summary`).
- **Quick Deletes (`quick_deletes.py`, `db/updates.sql`):** 6 simple leaf-table `DELETE` actions inside transactions (`syn_bookmark`, `syn_favorite`, `syn_notification`, `syn_search_query`, `syn_resource_tag`, `syn_seat_assignment`) with confirmation prompts, RBAC gating, and BEFORE/AFTER row counts.
