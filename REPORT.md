# E-Library Portal — Complete Buttons & SQL Queries Report

- **Generated:** 2026-12-22 11:16:44
- **Database:** `elibrary` (MariaDB `11.8.6`, **115 tables**, **20 rows per table / 2,300 rows total**)
- **Total Report Buttons:** **54** (each sidebar item has a **Run** button + an **SQL** button)
- **SQL Viewer:** Pinned at the bottom-right corner of the UI

## 1. Authentication SQL (Login Page)

Authenticates users via parameterized SQL checking `USER.Email` and `SHA2(password, 256)` against `USER.Password_Hash`:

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
| **ADMIN** | System Admin, Institution Admin, Senior Librarian | 54 / 54 | 115 / 115 |
| **SECURITY** | Security Analyst, Compliance Officer | 30 / 54 | 96 / 115 |
| **STAFF** | Librarian, Archivist, Cataloger, Editor, Moderator, Curator, Acquisitions, Licensing, Billing, Support | 44 / 54 | 100 / 115 |
| **USER** | Reader, Student, Faculty, Researcher, Guest | 23 / 54 | 0 / 115 |

## 3. Summary Table of All 54 Report Buttons

| # | Category | Button Label | Allowed Roles | Scoped | Live Rows |
|---|---|---|---|---|---|
| 1 | My Account | **My Profile & Role** | USER, STAFF, SECURITY, ADMIN | User (`User_ID`) | 1 |
| 2 | My Account | **My Loans** | USER, STAFF, SECURITY, ADMIN | User (`User_ID`) | 1 |
| 3 | My Account | **My Holds** | USER, STAFF, SECURITY, ADMIN | User (`User_ID`) | 1 |
| 4 | My Account | **My Downloads** | USER, STAFF, SECURITY, ADMIN | User (`User_ID`) | 1 |
| 5 | My Account | **My Bookmarks** | USER, STAFF, SECURITY, ADMIN | User (`User_ID`) | 1 |
| 6 | My Account | **My Notifications** | USER, STAFF, SECURITY, ADMIN | User (`User_ID`) | 1 |
| 7 | My Account | **My Subscriptions & Invoices** | USER, STAFF, SECURITY, ADMIN | User (`User_ID`) | 1 |
| 8 | Catalog & Resources | **Top Resources with Most Authors** | USER, STAFF, SECURITY, ADMIN | Global | 10 |
| 9 | Catalog & Resources | **Authors List (Full Name)** | USER, STAFF, SECURITY, ADMIN | Global | 20 |
| 10 | Catalog & Resources | **Authors by Resource Count** | USER, STAFF, SECURITY, ADMIN | Global | 20 |
| 11 | Catalog & Resources | **Resources, Publishers & Categories** | USER, STAFF, SECURITY, ADMIN | Global | 20 |
| 12 | Catalog & Resources | **Available Resources After 2015** | USER, STAFF, SECURITY, ADMIN | Global | 8 |
| 13 | Catalog & Resources | **Resource Count per Category** | USER, STAFF, SECURITY, ADMIN | Global | 20 |
| 14 | Catalog & Resources | **Languages in the Library** | USER, STAFF, SECURITY, ADMIN | Global | 20 |
| 15 | Catalog & Resources | **Chapters per Resource** | USER, STAFF, SECURITY, ADMIN | Global | 20 |
| 16 | Catalog & Resources | **Series by Resource Count** | USER, STAFF, SECURITY, ADMIN | Global | 20 |
| 17 | Catalog & Resources | **Publishers by Resource Count** | USER, STAFF, SECURITY, ADMIN | Global | 20 |
| 18 | Reader Engagement & Reviews | **Highest-Rated Resources** | USER, STAFF, SECURITY, ADMIN | Global | 8 |
| 19 | Reader Engagement & Reviews | **Most Downloaded Resources** | USER, STAFF, SECURITY, ADMIN | Global | 10 |
| 20 | Reader Engagement & Reviews | **Most Favorited Resources** | USER, STAFF, SECURITY, ADMIN | Global | 10 |
| 21 | Reader Engagement & Reviews | **Public Reading Lists** | USER, STAFF, SECURITY, ADMIN | Global | 20 |
| 22 | Reader Engagement & Reviews | **Downloads Grouped by User** | STAFF, ADMIN | Global | 20 |
| 23 | Reader Engagement & Reviews | **Reading Sessions by User** | STAFF, ADMIN | Global | 20 |
| 24 | Reader Engagement & Reviews | **Bookmarks Grouped by User** | STAFF, ADMIN | Global | 20 |
| 25 | Reader Engagement & Reviews | **Annotations Grouped by User** | STAFF, ADMIN | Global | 20 |
| 26 | Reader Engagement & Reviews | **Search Queries by User** | STAFF, ADMIN | Global | 20 |
| 27 | Reader Engagement & Reviews | **Reading Goals by User** | STAFF, ADMIN | Global | 20 |
| 28 | Reader Engagement & Reviews | **Top Users by Achievements** | STAFF, ADMIN | Global | 10 |
| 29 | Users, Roles & Institutions | **Active Users & Roles** | ADMIN | Global | 19 |
| 30 | Users, Roles & Institutions | **Role Permissions** | ADMIN | Global | 20 |
| 31 | Users, Roles & Institutions | **Notifications by User** | ADMIN | Global | 20 |
| 32 | Users, Roles & Institutions | **Institutions by Country** | USER, STAFF, SECURITY, ADMIN | Global | 10 |
| 33 | Loans, Requests & Holds | **Active Loans (Not Returned)** | STAFF, ADMIN | Global | 8 |
| 34 | Loans, Requests & Holds | **Top 15 Users by Loans** | STAFF, ADMIN | Global | 15 |
| 35 | Loans, Requests & Holds | **Resources with Most Loans** | STAFF, SECURITY, ADMIN | Global | 20 |
| 36 | Loans, Requests & Holds | **Resource Files with Most Loans** | STAFF, ADMIN | Global | 20 |
| 37 | Loans, Requests & Holds | **Holds by User** | STAFF, ADMIN | Global | 20 |
| 38 | Loans, Requests & Holds | **Pending Resource Requests** | STAFF, ADMIN | Global | 6 |
| 39 | Subscriptions, Billing & Licensing | **Revenue by Payment Method** | STAFF, ADMIN | Global | 2 |
| 40 | Subscriptions, Billing & Licensing | **Subscription Plan Revenue** | STAFF, ADMIN | Global | 20 |
| 41 | Subscriptions, Billing & Licensing | **Plans with Highest Promo Discount** | USER, STAFF, SECURITY, ADMIN | Global | 20 |
| 42 | Subscriptions, Billing & Licensing | **Subscriptions by User** | ADMIN | Global | 20 |
| 43 | Subscriptions, Billing & Licensing | **Invoices by User** | ADMIN | Global | 20 |
| 44 | Subscriptions, Billing & Licensing | **Payments by User** | ADMIN | Global | 20 |
| 45 | Subscriptions, Billing & Licensing | **Users with Most Refunds** | ADMIN | Global | 20 |
| 46 | Subscriptions, Billing & Licensing | **Refund Summary by Status** | STAFF, ADMIN | Global | 2 |
| 47 | Subscriptions, Billing & Licensing | **License with Most Users** | STAFF, ADMIN | Global | 20 |
| 48 | Subscriptions, Billing & Licensing | **License Agreements Summary** | STAFF, ADMIN | Global | 20 |
| 49 | Preservation, Storage & Rights | **Open Takedown Requests** | STAFF, SECURITY, ADMIN | Global | 10 |
| 50 | Preservation, Storage & Rights | **Preservation Copies by Region** | STAFF, SECURITY, ADMIN | Global | 15 |
| 51 | Preservation, Storage & Rights | **Storage Usage by File Format** | STAFF, SECURITY, ADMIN | Global | 20 |
| 52 | Security & Incident Response | **Open Incidents by Severity** | SECURITY, ADMIN | Global | 4 |
| 53 | Security & Incident Response | **Unpatched High/Critical CVEs** | SECURITY, ADMIN | Global | 2 |
| 54 | Security & Incident Response | **Analyst Workload (Hours)** | SECURITY, ADMIN | Global | 20 |

## 4. Detailed Queries (Grouped by Category)

### My Account

#### 1. My Profile & Role
- **Description:** Displays your account profile, role, and assigned permission from SQL.
- **Buttons:** `▶ My Profile & Role` (runs report + CSV/Print) · `SQL` (shows query at bottom-right)
- **Endpoint:** `GET /api/query/my-profile` · **CSV:** `GET /api/query/my-profile/csv`
- **Allowed Tiers:** `USER, STAFF, SECURITY, ADMIN`
- **Parameter:** `%s` = logged-in user's `User_ID` *(row count above tested with `User_ID = 1`)*
- **Live Row Count:** `1`

```sql
SELECT u.User_ID, CONCAT(u.First_Name, ' ', u.Last_Name) AS Full_Name,
       u.Email, u.Registration_Date, u.Account_Status, r.Role_Name,
       GROUP_CONCAT(p.Permission_Name ORDER BY p.Permission_Name SEPARATOR ', ') AS Permissions
FROM USER u
JOIN ROLE r ON u.Role_ID = r.Role_ID
LEFT JOIN HAS_PERMISSION hp ON r.Role_ID = hp.Role_ID
LEFT JOIN PERMISSION p ON hp.Permission_ID = p.Permission_ID
WHERE u.User_ID = %s
GROUP BY u.User_ID, u.First_Name, u.Last_Name, u.Email, u.Registration_Date, u.Account_Status, r.Role_Name;
```

#### 2. My Loans
- **Description:** Shows resources you have borrowed and their return status.
- **Buttons:** `▶ My Loans` (runs report + CSV/Print) · `SQL` (shows query at bottom-right)
- **Endpoint:** `GET /api/query/my-loans` · **CSV:** `GET /api/query/my-loans/csv`
- **Allowed Tiers:** `USER, STAFF, SECURITY, ADMIN`
- **Parameter:** `%s` = logged-in user's `User_ID` *(row count above tested with `User_ID = 1`)*
- **Live Row Count:** `1`

```sql
SELECT l.Loan_ID, r.Title, l.Issue_Date, l.Due_Date, l.Return_Date, l.Loan_Status
FROM LOAN l
JOIN RESOURCE r ON l.Resource_ID = r.Resource_ID
WHERE l.User_ID = %s
ORDER BY l.Issue_Date DESC;
```

#### 3. My Holds
- **Description:** Shows holds currently placed under your account.
- **Buttons:** `▶ My Holds` (runs report + CSV/Print) · `SQL` (shows query at bottom-right)
- **Endpoint:** `GET /api/query/my-holds` · **CSV:** `GET /api/query/my-holds/csv`
- **Allowed Tiers:** `USER, STAFF, SECURITY, ADMIN`
- **Parameter:** `%s` = logged-in user's `User_ID` *(row count above tested with `User_ID = 1`)*
- **Live Row Count:** `1`

```sql
SELECT h.Hold_ID, r.Title, h.Placed_At, h.Expires_At, h.Hold_Status
FROM HOLD h
JOIN RESOURCE r ON h.Resource_ID = r.Resource_ID
WHERE h.User_ID = %s
ORDER BY h.Placed_At DESC;
```

#### 4. My Downloads
- **Description:** Lists resources you downloaded along with download timestamps.
- **Buttons:** `▶ My Downloads` (runs report + CSV/Print) · `SQL` (shows query at bottom-right)
- **Endpoint:** `GET /api/query/my-downloads` · **CSV:** `GET /api/query/my-downloads/csv`
- **Allowed Tiers:** `USER, STAFF, SECURITY, ADMIN`
- **Parameter:** `%s` = logged-in user's `User_ID` *(row count above tested with `User_ID = 1`)*
- **Live Row Count:** `1`

```sql
SELECT d.Download_ID, r.Title, d.File_No, d.Downloaded_At
FROM DOWNLOAD d
JOIN RESOURCE r ON d.Resource_ID = r.Resource_ID
WHERE d.User_ID = %s
ORDER BY d.Downloaded_At DESC;
```

#### 5. My Bookmarks
- **Description:** Lists all bookmarks saved under your account.
- **Buttons:** `▶ My Bookmarks` (runs report + CSV/Print) · `SQL` (shows query at bottom-right)
- **Endpoint:** `GET /api/query/my-bookmarks` · **CSV:** `GET /api/query/my-bookmarks/csv`
- **Allowed Tiers:** `USER, STAFF, SECURITY, ADMIN`
- **Parameter:** `%s` = logged-in user's `User_ID` *(row count above tested with `User_ID = 1`)*
- **Live Row Count:** `1`

```sql
SELECT b.Bookmark_ID, r.Title, b.Label, b.Position_Type, b.Position_Value, b.Created_At
FROM BOOKMARK b
JOIN RESOURCE r ON b.Resource_ID = r.Resource_ID
WHERE b.User_ID = %s
ORDER BY b.Created_At DESC;
```

#### 6. My Notifications
- **Description:** Shows system and reminder notifications sent to you.
- **Buttons:** `▶ My Notifications` (runs report + CSV/Print) · `SQL` (shows query at bottom-right)
- **Endpoint:** `GET /api/query/my-notifications` · **CSV:** `GET /api/query/my-notifications/csv`
- **Allowed Tiers:** `USER, STAFF, SECURITY, ADMIN`
- **Parameter:** `%s` = logged-in user's `User_ID` *(row count above tested with `User_ID = 1`)*
- **Live Row Count:** `1`

```sql
SELECT Notification_ID, Type, Message, Created_At, Read_At
FROM NOTIFICATION
WHERE User_ID = %s
ORDER BY Created_At DESC;
```

#### 7. My Subscriptions & Invoices
- **Description:** Shows subscriptions held by your account and associated invoices.
- **Buttons:** `▶ My Subscriptions & Invoices` (runs report + CSV/Print) · `SQL` (shows query at bottom-right)
- **Endpoint:** `GET /api/query/my-subscriptions` · **CSV:** `GET /api/query/my-subscriptions/csv`
- **Allowed Tiers:** `USER, STAFF, SECURITY, ADMIN`
- **Parameter:** `%s` = logged-in user's `User_ID` *(row count above tested with `User_ID = 1`)*
- **Live Row Count:** `1`

```sql
SELECT s.Subscription_ID, sp.Plan_Name, s.Start_Date, s.End_Date, s.Agreed_Price,
       i.Invoice_Number, i.Total_Amount, i.Due_Date
FROM HOLDS h
JOIN SUBSCRIPTION s ON h.Subscription_ID = s.Subscription_ID
JOIN SUBSCRIPTION_PLAN sp ON s.Plan_ID = sp.Plan_ID
LEFT JOIN INVOICE i ON s.Subscription_ID = i.Subscription_ID
WHERE h.User_ID = %s
ORDER BY s.Start_Date DESC;
```

### Catalog & Resources

#### 8. Top Resources with Most Authors
- **Description:** Shows which resources have the highest number of contributing authors.
- **Buttons:** `▶ Top Resources with Most Authors` (runs report + CSV/Print) · `SQL` (shows query at bottom-right)
- **Endpoint:** `GET /api/query/top-resources-authors` · **CSV:** `GET /api/query/top-resources-authors/csv`
- **Allowed Tiers:** `USER, STAFF, SECURITY, ADMIN`
- **Live Row Count:** `10`

```sql
SELECT r.Title, COUNT(c.Author_ID) AS Author_Count
FROM RESOURCE r
JOIN CONTRIBUTES_TO c ON r.Resource_ID = c.Resource_ID
GROUP BY r.Resource_ID, r.Title
ORDER BY Author_Count DESC
LIMIT 10;
```

#### 9. Authors List (Full Name)
- **Description:** Lists unique authors with their concatenated full name and nationality.
- **Buttons:** `▶ Authors List (Full Name)` (runs report + CSV/Print) · `SQL` (shows query at bottom-right)
- **Endpoint:** `GET /api/query/authors-list` · **CSV:** `GET /api/query/authors-list/csv`
- **Allowed Tiers:** `USER, STAFF, SECURITY, ADMIN`
- **Live Row Count:** `20`

```sql
SELECT DISTINCT CONCAT(First_Name, ' ', Last_Name) AS Full_Name, Nationality
FROM AUTHOR
ORDER BY Full_Name;
```

#### 10. Authors by Resource Count
- **Description:** Counts how many resources each author has contributed to.
- **Buttons:** `▶ Authors by Resource Count` (runs report + CSV/Print) · `SQL` (shows query at bottom-right)
- **Endpoint:** `GET /api/query/authors-resource-count` · **CSV:** `GET /api/query/authors-resource-count/csv`
- **Allowed Tiers:** `USER, STAFF, SECURITY, ADMIN`
- **Live Row Count:** `20`

```sql
SELECT a.Author_ID, CONCAT(a.First_Name, ' ', a.Last_Name) AS Author_Name, COUNT(c.Resource_ID) AS Total_Resources
FROM AUTHOR a
JOIN CONTRIBUTES_TO c ON a.Author_ID = c.Author_ID
GROUP BY a.Author_ID, a.First_Name, a.Last_Name
ORDER BY Total_Resources DESC;
```

#### 11. Resources, Publishers & Categories
- **Description:** Displays each resource alongside its publisher and category.
- **Buttons:** `▶ Resources, Publishers & Categories` (runs report + CSV/Print) · `SQL` (shows query at bottom-right)
- **Endpoint:** `GET /api/query/resources-publishers-categories` · **CSV:** `GET /api/query/resources-publishers-categories/csv`
- **Allowed Tiers:** `USER, STAFF, SECURITY, ADMIN`
- **Live Row Count:** `20`

```sql
SELECT r.Title, p.Name AS Publisher, cat.Category_Name
FROM RESOURCE r
JOIN PUBLISHES pub ON r.Resource_ID = pub.Resource_ID
JOIN PUBLISHER p ON pub.Publisher_ID = p.Publisher_ID
JOIN BELONGS_TO b ON r.Resource_ID = b.Resource_ID
JOIN CATEGORY cat ON b.Category_ID = cat.Category_ID
ORDER BY r.Title;
```

#### 12. Available Resources After 2015
- **Description:** Filters resources that are currently available and published after 2015.
- **Buttons:** `▶ Available Resources After 2015` (runs report + CSV/Print) · `SQL` (shows query at bottom-right)
- **Endpoint:** `GET /api/query/available-after-2015` · **CSV:** `GET /api/query/available-after-2015/csv`
- **Allowed Tiers:** `USER, STAFF, SECURITY, ADMIN`
- **Live Row Count:** `8`

```sql
SELECT Title, Resource_Type, Publication_Year, Edition
FROM RESOURCE
WHERE Status = 'Available' AND Publication_Year > 2015
ORDER BY Publication_Year DESC;
```

#### 13. Resource Count per Category
- **Description:** Counts how many resources belong to each category.
- **Buttons:** `▶ Resource Count per Category` (runs report + CSV/Print) · `SQL` (shows query at bottom-right)
- **Endpoint:** `GET /api/query/resources-per-category` · **CSV:** `GET /api/query/resources-per-category/csv`
- **Allowed Tiers:** `USER, STAFF, SECURITY, ADMIN`
- **Live Row Count:** `20`

```sql
SELECT cat.Category_Name, COUNT(b.Resource_ID) AS Resource_Count
FROM CATEGORY cat
JOIN BELONGS_TO b ON cat.Category_ID = b.Category_ID
GROUP BY cat.Category_ID, cat.Category_Name
HAVING COUNT(b.Resource_ID) >= 1
ORDER BY Resource_Count DESC;
```

#### 14. Languages in the Library
- **Description:** Counts how many resources are available in each language.
- **Buttons:** `▶ Languages in the Library` (runs report + CSV/Print) · `SQL` (shows query at bottom-right)
- **Endpoint:** `GET /api/query/languages-library` · **CSV:** `GET /api/query/languages-library/csv`
- **Allowed Tiers:** `USER, STAFF, SECURITY, ADMIN`
- **Live Row Count:** `20`

```sql
SELECT l.Language_Code, l.Language_Name, COUNT(il.Resource_ID) AS Resource_Count
FROM LANGUAGE l
JOIN IN_LANGUAGE il ON l.Language_Code = il.Language_Code
GROUP BY l.Language_Code, l.Language_Name
ORDER BY Resource_Count DESC;
```

#### 15. Chapters per Resource
- **Description:** Counts how many chapters each resource has.
- **Buttons:** `▶ Chapters per Resource` (runs report + CSV/Print) · `SQL` (shows query at bottom-right)
- **Endpoint:** `GET /api/query/chapters-per-resource` · **CSV:** `GET /api/query/chapters-per-resource/csv`
- **Allowed Tiers:** `USER, STAFF, SECURITY, ADMIN`
- **Live Row Count:** `20`

```sql
SELECT r.Resource_ID, r.Title, COUNT(ch.Chapter_No) AS Total_Chapters
FROM RESOURCE r
JOIN CHAPTER ch ON r.Resource_ID = ch.Resource_ID
GROUP BY r.Resource_ID, r.Title
ORDER BY Total_Chapters DESC;
```

#### 16. Series by Resource Count
- **Description:** Counts how many resources belong to each series.
- **Buttons:** `▶ Series by Resource Count` (runs report + CSV/Print) · `SQL` (shows query at bottom-right)
- **Endpoint:** `GET /api/query/series-resource-count` · **CSV:** `GET /api/query/series-resource-count/csv`
- **Allowed Tiers:** `USER, STAFF, SECURITY, ADMIN`
- **Live Row Count:** `20`

```sql
SELECT sr.Series_ID, sr.Title AS Series_Title, COUNT(po.Resource_ID) AS Total_Resources
FROM SERIES sr
JOIN PART_OF po ON sr.Series_ID = po.Series_ID
GROUP BY sr.Series_ID, sr.Title
ORDER BY Total_Resources DESC;
```

#### 17. Publishers by Resource Count
- **Description:** Counts how many resources each publisher has published.
- **Buttons:** `▶ Publishers by Resource Count` (runs report + CSV/Print) · `SQL` (shows query at bottom-right)
- **Endpoint:** `GET /api/query/publishers-resource-count` · **CSV:** `GET /api/query/publishers-resource-count/csv`
- **Allowed Tiers:** `USER, STAFF, SECURITY, ADMIN`
- **Live Row Count:** `20`

```sql
SELECT p.Publisher_ID, p.Name AS Publisher_Name, COUNT(pub.Resource_ID) AS Total_Resources
FROM PUBLISHER p
JOIN PUBLISHES pub ON p.Publisher_ID = pub.Publisher_ID
GROUP BY p.Publisher_ID, p.Name
ORDER BY Total_Resources DESC;
```

### Reader Engagement & Reviews

#### 18. Highest-Rated Resources
- **Description:** Lists resources with an average rating of 4 or higher and their review count.
- **Buttons:** `▶ Highest-Rated Resources` (runs report + CSV/Print) · `SQL` (shows query at bottom-right)
- **Endpoint:** `GET /api/query/highest-rated` · **CSV:** `GET /api/query/highest-rated/csv`
- **Allowed Tiers:** `USER, STAFF, SECURITY, ADMIN`
- **Live Row Count:** `8`

```sql
SELECT r.Title, ROUND(AVG(rv.Rating), 2) AS Avg_Rating, COUNT(rv.Review_ID) AS Review_Count
FROM RESOURCE r
JOIN REVIEW rv ON r.Resource_ID = rv.Resource_ID
GROUP BY r.Resource_ID, r.Title
HAVING AVG(rv.Rating) >= 4
ORDER BY Avg_Rating DESC, Review_Count DESC;
```

#### 19. Most Downloaded Resources
- **Description:** Ranks the top 10 resources by total downloads.
- **Buttons:** `▶ Most Downloaded Resources` (runs report + CSV/Print) · `SQL` (shows query at bottom-right)
- **Endpoint:** `GET /api/query/most-downloaded` · **CSV:** `GET /api/query/most-downloaded/csv`
- **Allowed Tiers:** `USER, STAFF, SECURITY, ADMIN`
- **Live Row Count:** `10`

```sql
SELECT r.Title, COUNT(d.Download_ID) AS Total_Downloads
FROM RESOURCE r
JOIN DOWNLOAD d ON r.Resource_ID = d.Resource_ID
GROUP BY r.Resource_ID, r.Title
ORDER BY Total_Downloads DESC
LIMIT 10;
```

#### 20. Most Favorited Resources
- **Description:** Ranks the top 10 resources added to user favorites.
- **Buttons:** `▶ Most Favorited Resources` (runs report + CSV/Print) · `SQL` (shows query at bottom-right)
- **Endpoint:** `GET /api/query/most-favorited` · **CSV:** `GET /api/query/most-favorited/csv`
- **Allowed Tiers:** `USER, STAFF, SECURITY, ADMIN`
- **Live Row Count:** `10`

```sql
SELECT r.Title, COUNT(f.User_ID) AS Favorite_Count
FROM RESOURCE r
JOIN FAVORITES f ON r.Resource_ID = f.Resource_ID
GROUP BY r.Resource_ID, r.Title
ORDER BY Favorite_Count DESC
LIMIT 10;
```

#### 21. Public Reading Lists
- **Description:** Shows reading lists, visibility, and total items inside.
- **Buttons:** `▶ Public Reading Lists` (runs report + CSV/Print) · `SQL` (shows query at bottom-right)
- **Endpoint:** `GET /api/query/reading-lists-size` · **CSV:** `GET /api/query/reading-lists-size/csv`
- **Allowed Tiers:** `USER, STAFF, SECURITY, ADMIN`
- **Live Row Count:** `20`

```sql
SELECT rl.List_Name, rl.Visibility, COUNT(c.Resource_ID) AS Total_Items
FROM READING_LIST rl
JOIN CONTAINS c ON rl.List_ID = c.List_ID
GROUP BY rl.List_ID, rl.List_Name, rl.Visibility
ORDER BY Total_Items DESC;
```

#### 22. Downloads Grouped by User
- **Description:** Counts total downloads per user.
- **Buttons:** `▶ Downloads Grouped by User` (runs report + CSV/Print) · `SQL` (shows query at bottom-right)
- **Endpoint:** `GET /api/query/downloads-by-user` · **CSV:** `GET /api/query/downloads-by-user/csv`
- **Allowed Tiers:** `STAFF, ADMIN`
- **Live Row Count:** `20`

```sql
SELECT CONCAT(u.First_Name, ' ', u.Last_Name) AS Username, COUNT(d.Download_ID) AS Total_Downloads
FROM USER u
JOIN DOWNLOAD d ON u.User_ID = d.User_ID
GROUP BY u.User_ID, u.First_Name, u.Last_Name
ORDER BY Total_Downloads DESC;
```

#### 23. Reading Sessions by User
- **Description:** Counts total reading sessions per user.
- **Buttons:** `▶ Reading Sessions by User` (runs report + CSV/Print) · `SQL` (shows query at bottom-right)
- **Endpoint:** `GET /api/query/reading-sessions-by-user` · **CSV:** `GET /api/query/reading-sessions-by-user/csv`
- **Allowed Tiers:** `STAFF, ADMIN`
- **Live Row Count:** `20`

```sql
SELECT CONCAT(u.First_Name, ' ', u.Last_Name) AS Username, COUNT(rs.Session_ID) AS Total_Sessions
FROM USER u
JOIN READING_SESSION rs ON u.User_ID = rs.User_ID
GROUP BY u.User_ID, u.First_Name, u.Last_Name
ORDER BY Total_Sessions DESC;
```

#### 24. Bookmarks Grouped by User
- **Description:** Counts total bookmarks saved per user.
- **Buttons:** `▶ Bookmarks Grouped by User` (runs report + CSV/Print) · `SQL` (shows query at bottom-right)
- **Endpoint:** `GET /api/query/bookmarks-by-user` · **CSV:** `GET /api/query/bookmarks-by-user/csv`
- **Allowed Tiers:** `STAFF, ADMIN`
- **Live Row Count:** `20`

```sql
SELECT CONCAT(u.First_Name, ' ', u.Last_Name) AS Username, COUNT(b.Bookmark_ID) AS Total_Bookmarks
FROM USER u
JOIN BOOKMARK b ON u.User_ID = b.User_ID
GROUP BY u.User_ID, u.First_Name, u.Last_Name
ORDER BY Total_Bookmarks DESC;
```

#### 25. Annotations Grouped by User
- **Description:** Counts total highlights and annotations created per user.
- **Buttons:** `▶ Annotations Grouped by User` (runs report + CSV/Print) · `SQL` (shows query at bottom-right)
- **Endpoint:** `GET /api/query/annotations-by-user` · **CSV:** `GET /api/query/annotations-by-user/csv`
- **Allowed Tiers:** `STAFF, ADMIN`
- **Live Row Count:** `20`

```sql
SELECT CONCAT(u.First_Name, ' ', u.Last_Name) AS Username, COUNT(a.Annotation_ID) AS Total_Annotations
FROM USER u
JOIN ANNOTATION a ON u.User_ID = a.User_ID
GROUP BY u.User_ID, u.First_Name, u.Last_Name
ORDER BY Total_Annotations DESC;
```

#### 26. Search Queries by User
- **Description:** Counts total searches and average result count per user.
- **Buttons:** `▶ Search Queries by User` (runs report + CSV/Print) · `SQL` (shows query at bottom-right)
- **Endpoint:** `GET /api/query/search-queries-by-user` · **CSV:** `GET /api/query/search-queries-by-user/csv`
- **Allowed Tiers:** `STAFF, ADMIN`
- **Live Row Count:** `20`

```sql
SELECT u.User_ID, CONCAT(u.First_Name, ' ', u.Last_Name) AS Full_Name, COUNT(sq.Query_ID) AS Total_Searches, ROUND(AVG(sq.Result_Count), 2) AS Avg_Results
FROM USER u
JOIN SEARCH_QUERY sq ON u.User_ID = sq.User_ID
GROUP BY u.User_ID, u.First_Name, u.Last_Name
ORDER BY Total_Searches DESC;
```

#### 27. Reading Goals by User
- **Description:** Totals reading goals, target pages, and target books per user.
- **Buttons:** `▶ Reading Goals by User` (runs report + CSV/Print) · `SQL` (shows query at bottom-right)
- **Endpoint:** `GET /api/query/reading-goals-by-user` · **CSV:** `GET /api/query/reading-goals-by-user/csv`
- **Allowed Tiers:** `STAFF, ADMIN`
- **Live Row Count:** `20`

```sql
SELECT u.User_ID, CONCAT(u.First_Name, ' ', u.Last_Name) AS Full_Name, COUNT(rg.Goal_ID) AS Total_Goals, SUM(rg.Target_Pages) AS Total_Target_Pages, SUM(rg.Target_Books) AS Total_Target_Books
FROM USER u
JOIN READING_GOAL rg ON u.User_ID = rg.User_ID
GROUP BY u.User_ID, u.First_Name, u.Last_Name
ORDER BY Total_Goals DESC;
```

#### 28. Top Users by Achievements
- **Description:** Finds users who have earned the most achievement badges.
- **Buttons:** `▶ Top Users by Achievements` (runs report + CSV/Print) · `SQL` (shows query at bottom-right)
- **Endpoint:** `GET /api/query/top-users-achievements` · **CSV:** `GET /api/query/top-users-achievements/csv`
- **Allowed Tiers:** `STAFF, ADMIN`
- **Live Row Count:** `10`

```sql
SELECT CONCAT(u.First_Name, ' ', u.Last_Name) AS User_Name, COUNT(e.Achievement_ID) AS Badges_Earned
FROM USER u
JOIN EARNS e ON u.User_ID = e.User_ID
GROUP BY u.User_ID, u.First_Name, u.Last_Name
ORDER BY Badges_Earned DESC
LIMIT 10;
```

### Users, Roles & Institutions

#### 29. Active Users & Roles
- **Description:** Lists all active user accounts with their full name, email, and role.
- **Buttons:** `▶ Active Users & Roles` (runs report + CSV/Print) · `SQL` (shows query at bottom-right)
- **Endpoint:** `GET /api/query/active-users-roles` · **CSV:** `GET /api/query/active-users-roles/csv`
- **Allowed Tiers:** `ADMIN`
- **Live Row Count:** `19`

```sql
SELECT CONCAT(u.First_Name, ' ', u.Last_Name) AS User_Name, u.Email, ro.Role_Name
FROM USER u
JOIN ROLE ro ON u.Role_ID = ro.Role_ID
WHERE u.Account_Status = 'Active'
ORDER BY ro.Role_Name, User_Name;
```

#### 30. Role Permissions
- **Description:** Shows which permissions are granted to each role.
- **Buttons:** `▶ Role Permissions` (runs report + CSV/Print) · `SQL` (shows query at bottom-right)
- **Endpoint:** `GET /api/query/role-permissions` · **CSV:** `GET /api/query/role-permissions/csv`
- **Allowed Tiers:** `ADMIN`
- **Live Row Count:** `20`

```sql
SELECT ro.Role_Name, p.Permission_Name
FROM ROLE ro
JOIN HAS_PERMISSION hp ON ro.Role_ID = hp.Role_ID
JOIN PERMISSION p ON hp.Permission_ID = p.Permission_ID
ORDER BY ro.Role_Name;
```

#### 31. Notifications by User
- **Description:** Counts total notifications sent to each user.
- **Buttons:** `▶ Notifications by User` (runs report + CSV/Print) · `SQL` (shows query at bottom-right)
- **Endpoint:** `GET /api/query/notifications-by-user` · **CSV:** `GET /api/query/notifications-by-user/csv`
- **Allowed Tiers:** `ADMIN`
- **Live Row Count:** `20`

```sql
SELECT u.User_ID, CONCAT(u.First_Name, ' ', u.Last_Name) AS Full_Name, COUNT(n.Notification_ID) AS Total_Notifications
FROM USER u
JOIN NOTIFICATION n ON u.User_ID = n.User_ID
GROUP BY u.User_ID, u.First_Name, u.Last_Name
ORDER BY Total_Notifications DESC;
```

#### 32. Institutions by Country
- **Description:** Counts partner institutions grouped by country.
- **Buttons:** `▶ Institutions by Country` (runs report + CSV/Print) · `SQL` (shows query at bottom-right)
- **Endpoint:** `GET /api/query/institutions-by-country` · **CSV:** `GET /api/query/institutions-by-country/csv`
- **Allowed Tiers:** `USER, STAFF, SECURITY, ADMIN`
- **Live Row Count:** `10`

```sql
SELECT c.Country, COUNT(i.Institution_ID) AS Institution_Count
FROM INSTITUTION i
JOIN CITY c ON i.City = c.City
GROUP BY c.Country
HAVING COUNT(i.Institution_ID) >= 1
ORDER BY Institution_Count DESC;
```

### Loans, Requests & Holds

#### 33. Active Loans (Not Returned)
- **Description:** Displays currently borrowed resources that have no return date yet.
- **Buttons:** `▶ Active Loans (Not Returned)` (runs report + CSV/Print) · `SQL` (shows query at bottom-right)
- **Endpoint:** `GET /api/query/active-loans` · **CSV:** `GET /api/query/active-loans/csv`
- **Allowed Tiers:** `STAFF, ADMIN`
- **Live Row Count:** `8`

```sql
SELECT CONCAT(u.First_Name, ' ', u.Last_Name) AS Borrower, r.Title, l.Issue_Date, l.Due_Date
FROM LOAN l
JOIN USER u ON l.User_ID = u.User_ID
JOIN RESOURCE r ON l.Resource_ID = r.Resource_ID
WHERE l.Return_Date IS NULL
ORDER BY l.Due_Date;
```

#### 34. Top 15 Users by Loans
- **Description:** Ranks the top 15 users with the most loans.
- **Buttons:** `▶ Top 15 Users by Loans` (runs report + CSV/Print) · `SQL` (shows query at bottom-right)
- **Endpoint:** `GET /api/query/top-15-loans-users` · **CSV:** `GET /api/query/top-15-loans-users/csv`
- **Allowed Tiers:** `STAFF, ADMIN`
- **Live Row Count:** `15`

```sql
SELECT u.User_ID, CONCAT(u.First_Name, ' ', u.Last_Name) AS Full_Name, COUNT(l.Loan_ID) AS Total_Loans
FROM USER u
JOIN LOAN l ON u.User_ID = l.User_ID
GROUP BY u.User_ID, u.First_Name, u.Last_Name
ORDER BY Total_Loans DESC
LIMIT 15;
```

#### 35. Resources with Most Loans
- **Description:** Counts total loans for each resource.
- **Buttons:** `▶ Resources with Most Loans` (runs report + CSV/Print) · `SQL` (shows query at bottom-right)
- **Endpoint:** `GET /api/query/resources-most-loans` · **CSV:** `GET /api/query/resources-most-loans/csv`
- **Allowed Tiers:** `STAFF, SECURITY, ADMIN`
- **Live Row Count:** `20`

```sql
SELECT r.Resource_ID, r.Title, COUNT(l.Loan_ID) AS Total_Loans
FROM RESOURCE r
JOIN LOAN l ON r.Resource_ID = l.Resource_ID
GROUP BY r.Resource_ID, r.Title
ORDER BY Total_Loans DESC;
```

#### 36. Resource Files with Most Loans
- **Description:** Counts loans linked to each resource file's parent resource.
- **Buttons:** `▶ Resource Files with Most Loans` (runs report + CSV/Print) · `SQL` (shows query at bottom-right)
- **Endpoint:** `GET /api/query/resource-files-most-loans` · **CSV:** `GET /api/query/resource-files-most-loans/csv`
- **Allowed Tiers:** `STAFF, ADMIN`
- **Live Row Count:** `20`

```sql
SELECT rf.Resource_ID, rf.File_No, r.Title, COUNT(l.Loan_ID) AS Total_Loans
FROM RESOURCE_FILE rf
JOIN RESOURCE r ON rf.Resource_ID = r.Resource_ID
JOIN LOAN l ON rf.Resource_ID = l.Resource_ID
GROUP BY rf.Resource_ID, rf.File_No, r.Title
ORDER BY Total_Loans DESC;
```

#### 37. Holds by User
- **Description:** Counts total holds placed by each user.
- **Buttons:** `▶ Holds by User` (runs report + CSV/Print) · `SQL` (shows query at bottom-right)
- **Endpoint:** `GET /api/query/holds-by-user` · **CSV:** `GET /api/query/holds-by-user/csv`
- **Allowed Tiers:** `STAFF, ADMIN`
- **Live Row Count:** `20`

```sql
SELECT u.User_ID, CONCAT(u.First_Name, ' ', u.Last_Name) AS Full_Name, COUNT(h.Hold_ID) AS Total_Holds
FROM USER u
JOIN HOLD h ON u.User_ID = h.User_ID
GROUP BY u.User_ID, u.First_Name, u.Last_Name
ORDER BY Total_Holds DESC;
```

#### 38. Pending Resource Requests
- **Description:** Lists user-requested resources still waiting for a decision.
- **Buttons:** `▶ Pending Resource Requests` (runs report + CSV/Print) · `SQL` (shows query at bottom-right)
- **Endpoint:** `GET /api/query/pending-requests` · **CSV:** `GET /api/query/pending-requests/csv`
- **Allowed Tiers:** `STAFF, ADMIN`
- **Live Row Count:** `6`

```sql
SELECT CONCAT(u.First_Name, ' ', u.Last_Name) AS Requested_By, rr.Requested_Title, rr.Requested_Author, rr.Requested_At
FROM RESOURCE_REQUEST rr
JOIN USER u ON rr.User_ID = u.User_ID
WHERE rr.Request_Status = 'Pending'
ORDER BY rr.Requested_At;
```

### Subscriptions, Billing & Licensing

#### 39. Revenue by Payment Method
- **Description:** Totals paid revenue and payment count grouped by payment method.
- **Buttons:** `▶ Revenue by Payment Method` (runs report + CSV/Print) · `SQL` (shows query at bottom-right)
- **Endpoint:** `GET /api/query/revenue-by-method` · **CSV:** `GET /api/query/revenue-by-method/csv`
- **Allowed Tiers:** `STAFF, ADMIN`
- **Live Row Count:** `2`

```sql
SELECT Method, COUNT(Payment_ID) AS Payment_Count, SUM(Amount) AS Total_Revenue
FROM PAYMENT
WHERE Payment_Status = 'Paid'
GROUP BY Method
ORDER BY Total_Revenue DESC;
```

#### 40. Subscription Plan Revenue
- **Description:** Shows subscriber count and total agreed price per subscription plan.
- **Buttons:** `▶ Subscription Plan Revenue` (runs report + CSV/Print) · `SQL` (shows query at bottom-right)
- **Endpoint:** `GET /api/query/plan-revenue` · **CSV:** `GET /api/query/plan-revenue/csv`
- **Allowed Tiers:** `STAFF, ADMIN`
- **Live Row Count:** `20`

```sql
SELECT sp.Plan_Name, COUNT(s.Subscription_ID) AS Subscribers, SUM(s.Agreed_Price) AS Total_Value
FROM SUBSCRIPTION_PLAN sp
JOIN SUBSCRIPTION s ON sp.Plan_ID = s.Plan_ID
GROUP BY sp.Plan_ID, sp.Plan_Name
ORDER BY Total_Value DESC;
```

#### 41. Plans with Highest Promo Discount
- **Description:** Finds the maximum promo code discount available per subscription plan.
- **Buttons:** `▶ Plans with Highest Promo Discount` (runs report + CSV/Print) · `SQL` (shows query at bottom-right)
- **Endpoint:** `GET /api/query/plan-highest-promo` · **CSV:** `GET /api/query/plan-highest-promo/csv`
- **Allowed Tiers:** `USER, STAFF, SECURITY, ADMIN`
- **Live Row Count:** `20`

```sql
SELECT sp.Plan_ID, sp.Plan_Name, MAX(pc.Discount_Percent) AS Highest_Discount
FROM SUBSCRIPTION_PLAN sp
JOIN APPLIES_TO ap ON sp.Plan_ID = ap.Plan_ID
JOIN PROMO_CODE pc ON ap.Promo_ID = pc.Promo_ID
GROUP BY sp.Plan_ID, sp.Plan_Name
ORDER BY Highest_Discount DESC;
```

#### 42. Subscriptions by User
- **Description:** Totals subscription count and agreed price per user.
- **Buttons:** `▶ Subscriptions by User` (runs report + CSV/Print) · `SQL` (shows query at bottom-right)
- **Endpoint:** `GET /api/query/subscriptions-by-user` · **CSV:** `GET /api/query/subscriptions-by-user/csv`
- **Allowed Tiers:** `ADMIN`
- **Live Row Count:** `20`

```sql
SELECT u.User_ID, CONCAT(u.First_Name, ' ', u.Last_Name) AS Full_Name, COUNT(s.Subscription_ID) AS Total_Subscriptions, SUM(s.Agreed_Price) AS Total_Subscription_Value
FROM USER u
JOIN HOLDS h ON u.User_ID = h.User_ID
JOIN SUBSCRIPTION s ON h.Subscription_ID = s.Subscription_ID
GROUP BY u.User_ID, u.First_Name, u.Last_Name
ORDER BY Total_Subscriptions DESC, Total_Subscription_Value DESC;
```

#### 43. Invoices by User
- **Description:** Totals invoice count, billed amount, and highest invoice per user.
- **Buttons:** `▶ Invoices by User` (runs report + CSV/Print) · `SQL` (shows query at bottom-right)
- **Endpoint:** `GET /api/query/invoices-by-user` · **CSV:** `GET /api/query/invoices-by-user/csv`
- **Allowed Tiers:** `ADMIN`
- **Live Row Count:** `20`

```sql
SELECT u.User_ID, CONCAT(u.First_Name, ' ', u.Last_Name) AS Full_Name, COUNT(i.Invoice_ID) AS Total_Invoices, SUM(i.Total_Amount) AS Total_Billed, MAX(i.Total_Amount) AS Highest_Invoice
FROM USER u
JOIN HOLDS h ON u.User_ID = h.User_ID
JOIN SUBSCRIPTION s ON h.Subscription_ID = s.Subscription_ID
JOIN INVOICE i ON s.Subscription_ID = i.Subscription_ID
GROUP BY u.User_ID, u.First_Name, u.Last_Name
ORDER BY Total_Billed DESC;
```

#### 44. Payments by User
- **Description:** Totals payment count, amount paid, and average payment per user.
- **Buttons:** `▶ Payments by User` (runs report + CSV/Print) · `SQL` (shows query at bottom-right)
- **Endpoint:** `GET /api/query/payments-by-user` · **CSV:** `GET /api/query/payments-by-user/csv`
- **Allowed Tiers:** `ADMIN`
- **Live Row Count:** `20`

```sql
SELECT u.User_ID, CONCAT(u.First_Name, ' ', u.Last_Name) AS Full_Name, COUNT(p.Payment_ID) AS Total_Payments, SUM(p.Amount) AS Total_Paid, ROUND(AVG(p.Amount), 2) AS Avg_Payment
FROM USER u
JOIN HOLDS h ON u.User_ID = h.User_ID
JOIN SUBSCRIPTION s ON h.Subscription_ID = s.Subscription_ID
JOIN INVOICE i ON s.Subscription_ID = i.Subscription_ID
JOIN PAYMENT p ON i.Invoice_ID = p.Invoice_ID
GROUP BY u.User_ID, u.First_Name, u.Last_Name
ORDER BY Total_Paid DESC;
```

#### 45. Users with Most Refunds
- **Description:** Counts refunds and sums refunded amounts per user.
- **Buttons:** `▶ Users with Most Refunds` (runs report + CSV/Print) · `SQL` (shows query at bottom-right)
- **Endpoint:** `GET /api/query/users-most-refunds` · **CSV:** `GET /api/query/users-most-refunds/csv`
- **Allowed Tiers:** `ADMIN`
- **Live Row Count:** `20`

```sql
SELECT u.User_ID, CONCAT(u.First_Name, ' ', u.Last_Name) AS Full_Name, COUNT(rf.Refund_ID) AS Total_Refunds, SUM(rf.Refund_Amount) AS Total_Refund_Amount
FROM USER u
JOIN HOLDS h ON u.User_ID = h.User_ID
JOIN SUBSCRIPTION s ON h.Subscription_ID = s.Subscription_ID
JOIN INVOICE i ON s.Subscription_ID = i.Subscription_ID
JOIN PAYMENT p ON i.Invoice_ID = p.Invoice_ID
JOIN REFUND rf ON p.Payment_ID = rf.Payment_ID
GROUP BY u.User_ID, u.First_Name, u.Last_Name
ORDER BY Total_Refunds DESC, Total_Refund_Amount DESC;
```

#### 46. Refund Summary by Status
- **Description:** Totals refund counts and amounts grouped by refund status.
- **Buttons:** `▶ Refund Summary by Status` (runs report + CSV/Print) · `SQL` (shows query at bottom-right)
- **Endpoint:** `GET /api/query/refund-summary` · **CSV:** `GET /api/query/refund-summary/csv`
- **Allowed Tiers:** `STAFF, ADMIN`
- **Live Row Count:** `2`

```sql
SELECT Refund_Status, COUNT(Refund_ID) AS Refund_Count, SUM(Refund_Amount) AS Total_Refunded
FROM REFUND
GROUP BY Refund_Status;
```

#### 47. License with Most Users
- **Description:** Counts distinct users borrowing under each license.
- **Buttons:** `▶ License with Most Users` (runs report + CSV/Print) · `SQL` (shows query at bottom-right)
- **Endpoint:** `GET /api/query/license-most-users` · **CSV:** `GET /api/query/license-most-users/csv`
- **Allowed Tiers:** `STAFF, ADMIN`
- **Live Row Count:** `20`

```sql
SELECT li.License_ID, li.License_Name, COUNT(DISTINCT l.User_ID) AS Total_Users
FROM LICENSE li
JOIN LICENSE_AGREEMENT la ON li.License_ID = la.License_ID
JOIN LOAN l ON la.Agreement_ID = l.Agreement_ID
GROUP BY li.License_ID, li.License_Name
ORDER BY Total_Users DESC;
```

#### 48. License Agreements Summary
- **Description:** Counts covered resources and loans per license agreement.
- **Buttons:** `▶ License Agreements Summary` (runs report + CSV/Print) · `SQL` (shows query at bottom-right)
- **Endpoint:** `GET /api/query/license-agreements-summary` · **CSV:** `GET /api/query/license-agreements-summary/csv`
- **Allowed Tiers:** `STAFF, ADMIN`
- **Live Row Count:** `20`

```sql
SELECT la.Agreement_ID, la.Agreement_Status, COUNT(DISTINCT c.Resource_ID) AS Total_Resources, COUNT(DISTINCT l.Loan_ID) AS Total_Loans
FROM LICENSE_AGREEMENT la
LEFT JOIN COVERS c ON la.Agreement_ID = c.Agreement_ID
LEFT JOIN LOAN l ON la.Agreement_ID = l.Agreement_ID
GROUP BY la.Agreement_ID, la.Agreement_Status
ORDER BY Total_Loans DESC;
```

### Preservation, Storage & Rights

#### 49. Open Takedown Requests
- **Description:** Lists unresolved copyright takedown requests with claimant info.
- **Buttons:** `▶ Open Takedown Requests` (runs report + CSV/Print) · `SQL` (shows query at bottom-right)
- **Endpoint:** `GET /api/query/open-takedowns` · **CSV:** `GET /api/query/open-takedowns/csv`
- **Allowed Tiers:** `STAFF, SECURITY, ADMIN`
- **Live Row Count:** `10`

```sql
SELECT r.Title, cl.Claimant_Name, t.Claimant_Email, t.Reason, t.Requested_At
FROM TAKEDOWN_REQUEST t
JOIN RESOURCE r ON t.Resource_ID = r.Resource_ID
JOIN CLAIMANT cl ON t.Claimant_Email = cl.Claimant_Email
WHERE t.Request_Status = 'Open'
ORDER BY t.Requested_At;
```

#### 50. Preservation Copies by Region
- **Description:** Counts stored resource copies grouped by region and storage type.
- **Buttons:** `▶ Preservation Copies by Region` (runs report + CSV/Print) · `SQL` (shows query at bottom-right)
- **Endpoint:** `GET /api/query/copies-by-region` · **CSV:** `GET /api/query/copies-by-region/csv`
- **Allowed Tiers:** `STAFF, SECURITY, ADMIN`
- **Live Row Count:** `15`

```sql
SELECT sl.Region, sl.Storage_Type, COUNT(rc.Copy_ID) AS Copy_Count
FROM RESOURCE_COPY rc
JOIN STORAGE_LOCATION sl ON rc.Location_ID = sl.Location_ID
GROUP BY sl.Region, sl.Storage_Type
ORDER BY Copy_Count DESC;
```

#### 51. Storage Usage by File Format
- **Description:** Shows file count and total bytes stored per format.
- **Buttons:** `▶ Storage Usage by File Format` (runs report + CSV/Print) · `SQL` (shows query at bottom-right)
- **Endpoint:** `GET /api/query/storage-by-format` · **CSV:** `GET /api/query/storage-by-format/csv`
- **Allowed Tiers:** `STAFF, SECURITY, ADMIN`
- **Live Row Count:** `20`

```sql
SELECT ff.Format_Name, COUNT(rf.Resource_ID) AS File_Count, SUM(rf.File_Size) AS Total_Bytes
FROM FILE_FORMAT ff
JOIN RESOURCE_FILE rf ON ff.Format_ID = rf.Format_ID
GROUP BY ff.Format_ID, ff.Format_Name
ORDER BY Total_Bytes DESC;
```

### Security & Incident Response

#### 52. Open Incidents by Severity
- **Description:** Totals open security incidents and estimated impact per severity.
- **Buttons:** `▶ Open Incidents by Severity` (runs report + CSV/Print) · `SQL` (shows query at bottom-right)
- **Endpoint:** `GET /api/query/open-incidents-severity` · **CSV:** `GET /api/query/open-incidents-severity/csv`
- **Allowed Tiers:** `SECURITY, ADMIN`
- **Live Row Count:** `4`

```sql
SELECT Severity, COUNT(Incident_ID) AS Incident_Count, SUM(Estimated_Impact_USD) AS Total_Impact
FROM INCIDENT
WHERE Status = 'Open'
GROUP BY Severity
ORDER BY Total_Impact DESC;
```

#### 53. Unpatched High/Critical CVEs
- **Description:** Finds High and Critical vulnerabilities without an available patch.
- **Buttons:** `▶ Unpatched High/Critical CVEs` (runs report + CSV/Print) · `SQL` (shows query at bottom-right)
- **Endpoint:** `GET /api/query/unpatched-vulns` · **CSV:** `GET /api/query/unpatched-vulns/csv`
- **Allowed Tiers:** `SECURITY, ADMIN`
- **Live Row Count:** `2`

```sql
SELECT v.CVE_Code, v.Title, v.CVSS_Score, cr.Severity
FROM VULNERABILITY v
JOIN CVSS_RATING cr ON v.CVSS_Score = cr.CVSS_Score
WHERE v.Patch_Available = 0 AND cr.Severity IN ('High', 'Critical')
ORDER BY v.CVSS_Score DESC;
```

#### 54. Analyst Workload (Hours)
- **Description:** Calculates total investigation hours logged by each analyst.
- **Buttons:** `▶ Analyst Workload (Hours)` (runs report + CSV/Print) · `SQL` (shows query at bottom-right)
- **Endpoint:** `GET /api/query/analyst-workload` · **CSV:** `GET /api/query/analyst-workload/csv`
- **Allowed Tiers:** `SECURITY, ADMIN`
- **Live Row Count:** `20`

```sql
SELECT CONCAT(u.First_Name, ' ', u.Last_Name) AS Analyst_Name, a.Analyst_Tier, SUM(inv.Hours_Spent) AS Total_Hours
FROM ANALYST a
JOIN USER u ON a.User_ID = u.User_ID
JOIN INVESTIGATION inv ON a.Analyst_ID = inv.Analyst_ID
GROUP BY a.Analyst_ID, u.First_Name, u.Last_Name, a.Analyst_Tier
ORDER BY Total_Hours DESC;
```

## 5. Table Browser Control

- **Controls:** Dropdown (`table-select`) + **`View Report`** button
- **Endpoint:** `GET /api/table/<table_name>?limit=50` *(validated against `information_schema.tables`)*
- **SQL Executed:**

```sql
SELECT * FROM `<table_name>` LIMIT 50;
```

- **Security Note:** Blocked for `USER` tier (`403`). `Password_Hash` values are masked as `•••••••• (SHA-256 hidden)`.
