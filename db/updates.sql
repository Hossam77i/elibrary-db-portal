-- =============================================================================
-- Alexandria E-Library — Quick Updates SQL (Synonyms, Views & 10 UPDATE Actions)
-- Engine: MariaDB 11.8.6 / MySQL 8 compatible (database: `elibrary`, 116 tables)
-- Note: MySQL/MariaDB has no CREATE SYNONYM, so each syn_* synonym is created
--       as a simple updatable alias view (SELECT * FROM <real_table>).
--       NO new base tables are created; derived attributes are computed in views.
-- =============================================================================

USE `elibrary`;

-- =============================================================================
-- PART 1: SYNONYMS (updatable alias views)
-- =============================================================================
CREATE OR REPLACE VIEW syn_invoice AS SELECT * FROM INVOICE;
CREATE OR REPLACE VIEW syn_payment AS SELECT * FROM PAYMENT;
CREATE OR REPLACE VIEW syn_promo_code AS SELECT * FROM PROMO_CODE;
CREATE OR REPLACE VIEW syn_redeems AS SELECT * FROM REDEEMS;
CREATE OR REPLACE VIEW syn_subscription AS SELECT * FROM SUBSCRIPTION;
CREATE OR REPLACE VIEW syn_subscription_plan AS SELECT * FROM SUBSCRIPTION_PLAN;
CREATE OR REPLACE VIEW syn_plan_type AS SELECT * FROM PLAN_TYPE;
CREATE OR REPLACE VIEW syn_seat_assignment AS SELECT * FROM Seat_Assignment;
CREATE OR REPLACE VIEW syn_reading_session AS SELECT * FROM READING_SESSION;
CREATE OR REPLACE VIEW syn_review AS SELECT * FROM REVIEW;
CREATE OR REPLACE VIEW syn_moderation_action AS SELECT * FROM MODERATION_ACTION;
CREATE OR REPLACE VIEW syn_resource AS SELECT * FROM RESOURCE;
CREATE OR REPLACE VIEW syn_takedown_request AS SELECT * FROM TAKEDOWN_REQUEST;
CREATE OR REPLACE VIEW syn_incident AS SELECT * FROM INCIDENT;
CREATE OR REPLACE VIEW syn_incident_vulnerability AS SELECT * FROM Incident_Vulnerability;
CREATE OR REPLACE VIEW syn_vulnerability AS SELECT * FROM VULNERABILITY;
CREATE OR REPLACE VIEW syn_user AS SELECT * FROM USER;

-- =============================================================================
-- PART 2: REPORTING VIEWS (using syn_* synonyms; derived columns computed here)
-- =============================================================================

-- View 1: v_invoice_balance (Action 1: Mark invoice as PAID)
-- INVOICE has no stored Invoice_Status/Paid_At; both are derived from PAYMENT.
CREATE OR REPLACE VIEW v_invoice_balance AS
SELECT i.Invoice_ID,
       i.Invoice_Number,
       i.Subscription_ID,
       i.Currency,
       i.Total_Amount AS Amount_Due,
       COALESCE(SUM(CASE WHEN p.Payment_Status = 'Paid' THEN p.Amount ELSE 0 END), 0.00) AS Amount_Paid,
       i.Total_Amount - COALESCE(SUM(CASE WHEN p.Payment_Status = 'Paid' THEN p.Amount ELSE 0 END), 0.00) AS Remaining_Balance,
       CASE
         WHEN i.Total_Amount - COALESCE(SUM(CASE WHEN p.Payment_Status = 'Paid' THEN p.Amount ELSE 0 END), 0.00) <= 0
         THEN 'PAID'
         ELSE 'UNPAID'
       END AS Invoice_Status,
       MAX(CASE WHEN p.Payment_Status = 'Paid' THEN p.Attempted_At ELSE NULL END) AS Paid_At
FROM syn_invoice i
LEFT JOIN syn_payment p ON i.Invoice_ID = p.Invoice_ID
GROUP BY i.Invoice_ID, i.Invoice_Number, i.Subscription_ID, i.Currency, i.Total_Amount;

-- View 2: v_invoice_discount (Action 2: Apply a promo code to an invoice)
-- PROMO_CODE has no stored Times_Used; derived from COUNT(syn_redeems).
CREATE OR REPLACE VIEW v_invoice_discount AS
SELECT i.Invoice_ID,
       i.Invoice_Number,
       i.Subscription_ID,
       i.Currency,
       i.Total_Amount AS Current_Total,
       rd.Promo_ID,
       pc.Code AS Promo_Code,
       COALESCE(pc.Discount_Percent, 0.00) AS Discount_Percent,
       ROUND(i.Total_Amount * COALESCE(pc.Discount_Percent, 0.00) / 100, 2) AS Discount_Amount,
       ROUND(i.Total_Amount - (i.Total_Amount * COALESCE(pc.Discount_Percent, 0.00) / 100), 2) AS Projected_New_Total,
       (SELECT COUNT(*) FROM syn_redeems r2 WHERE r2.Promo_ID = rd.Promo_ID) AS Times_Used
FROM syn_invoice i
LEFT JOIN syn_redeems rd ON i.Subscription_ID = rd.Subscription_ID
LEFT JOIN syn_promo_code pc ON rd.Promo_ID = pc.Promo_ID;

-- View 3: v_subscription_days_left (Action 3: Renew a subscription)
-- Derived Status is computed from Cancelled_At and End_Date.
CREATE OR REPLACE VIEW v_subscription_days_left AS
SELECT s.Subscription_ID,
       s.Plan_ID,
       sp.Plan_Name,
       sp.Duration_Days,
       s.Start_Date,
       s.End_Date,
       s.Cancelled_At,
       s.Auto_Renew,
       DATEDIFF(s.End_Date, CURDATE()) AS Days_Left,
       CASE
         WHEN s.Cancelled_At IS NOT NULL THEN 'Cancelled'
         WHEN s.End_Date < CURDATE() THEN 'Expired'
         ELSE 'Active'
       END AS Derived_Status
FROM syn_subscription s
JOIN syn_subscription_plan sp ON s.Plan_ID = sp.Plan_ID;

-- View 4: v_seats_available (Actions 4 & 5: Cancel/release seats & Reassign seat)
CREATE OR REPLACE VIEW v_seats_available AS
SELECT s.Subscription_ID,
       sp.Plan_Name,
       sp.Plan_Type,
       pt.Max_Seats,
       s.Cancelled_At,
       COUNT(CASE WHEN sa.Released_At IS NULL THEN 1 END) AS Active_Seats,
       pt.Max_Seats - COUNT(CASE WHEN sa.Released_At IS NULL THEN 1 END) AS Available_Seats
FROM syn_subscription s
JOIN syn_subscription_plan sp ON s.Plan_ID = sp.Plan_ID
JOIN syn_plan_type pt ON sp.Plan_Type = pt.Plan_Type
LEFT JOIN syn_seat_assignment sa ON s.Subscription_ID = sa.Subscription_ID
GROUP BY s.Subscription_ID, sp.Plan_Name, sp.Plan_Type, pt.Max_Seats, s.Cancelled_At;

-- View 5: v_plan_prices (Action 6: Raise or lower plan prices by percentage)
CREATE OR REPLACE VIEW v_plan_prices AS
SELECT sp.Plan_ID,
       sp.Plan_Name,
       sp.Plan_Type,
       sp.Price,
       sp.Currency,
       pt.Max_Seats,
       sp.Is_Active,
       COUNT(s.Subscription_ID) AS Subscriber_Count
FROM syn_subscription_plan sp
JOIN syn_plan_type pt ON sp.Plan_Type = pt.Plan_Type
LEFT JOIN syn_subscription s ON sp.Plan_ID = s.Plan_ID
GROUP BY sp.Plan_ID, sp.Plan_Name, sp.Plan_Type, sp.Price, sp.Currency, pt.Max_Seats, sp.Is_Active;

-- View 6: v_session_length (Action 7: Close a reading session)
-- Session_Length is derived using TIMESTAMPDIFF(MINUTE, Start_Time, End_Time).
CREATE OR REPLACE VIEW v_session_length AS
SELECT rs.Session_ID,
       rs.User_ID,
       CONCAT(u.First_Name, ' ', u.Last_Name) AS User_Name,
       rs.Resource_ID,
       r.Title,
       rs.Start_Time,
       rs.End_Time,
       TIMESTAMPDIFF(MINUTE, rs.Start_Time, rs.End_Time) AS Session_Length_Minutes
FROM syn_reading_session rs
JOIN syn_user u ON rs.User_ID = u.User_ID
JOIN syn_resource r ON rs.Resource_ID = r.Resource_ID;

-- View 7: v_resource_rating (Action 8: Approve or reject a review)
-- Review_Status & Average_Rating are derived from MODERATION_ACTION & REVIEW.
CREATE OR REPLACE VIEW v_resource_rating AS
SELECT r.Resource_ID,
       r.Title,
       COUNT(DISTINCT rv.Review_ID) AS Total_Reviews,
       COUNT(DISTINCT CASE WHEN ma.Action_Type = 'Approve' THEN rv.Review_ID END) AS Approved_Review_Count,
       ROUND(AVG(CASE WHEN ma.Action_Type = 'Approve' THEN rv.Rating END), 2) AS Approved_Avg_Rating
FROM syn_resource r
LEFT JOIN syn_review rv ON r.Resource_ID = rv.Resource_ID
LEFT JOIN syn_moderation_action ma ON rv.Review_ID = ma.Review_ID
GROUP BY r.Resource_ID, r.Title;

-- View 8: v_takedown_age (Action 9: Resolve a takedown request)
-- Uses Requested_At as Received_Date and Decided_At as Resolved_Date.
CREATE OR REPLACE VIEW v_takedown_age AS
SELECT t.Takedown_ID,
       t.Resource_ID,
       r.Title,
       t.Claimant_Email,
       t.Request_Status,
       t.Requested_At AS Received_Date,
       t.Decided_At AS Resolved_Date,
       DATEDIFF(COALESCE(t.Decided_At, NOW()), t.Requested_At) AS Days_Open,
       (SELECT COUNT(*) FROM syn_takedown_request t2 WHERE t2.Request_Status = 'Open') AS Open_Requests_Remaining
FROM syn_takedown_request t
JOIN syn_resource r ON t.Resource_ID = r.Resource_ID;

-- View 9: v_incident_summary (Action 10: Close a security incident)
CREATE OR REPLACE VIEW v_incident_summary AS
SELECT inc.Incident_ID,
       inc.Incident_Code,
       inc.Title,
       inc.Severity,
       inc.Status,
       inc.Detected_At,
       inc.Resolved_At,
       (SELECT COUNT(*) FROM syn_incident i2 WHERE i2.Status = 'Open') AS Open_Incidents_Count,
       COALESCE(MAX(v.CVSS_Score), 0.0) AS Highest_CVSS_Score,
       GROUP_CONCAT(DISTINCT v.CVE_Code ORDER BY v.CVE_Code SEPARATOR ', ') AS Linked_CVEs
FROM syn_incident inc
LEFT JOIN syn_incident_vulnerability iv ON inc.Incident_ID = iv.Incident_ID
LEFT JOIN syn_vulnerability v ON iv.Vulnerability_ID = v.Vulnerability_ID
GROUP BY inc.Incident_ID, inc.Incident_Code, inc.Title, inc.Severity,
         inc.Status, inc.Detected_At, inc.Resolved_At;

-- =============================================================================
-- PART 3: THE 10 PARAMETERIZED UPDATE STATEMENTS (Reference — executed in app.py
--         inside START TRANSACTION ... COMMIT / ROLLBACK with bound parameters)
-- =============================================================================

-- Action 1: Mark invoice as PAID
-- (Updates syn_payment because INVOICE derives Invoice_Status from PAYMENT.)
-- START TRANSACTION;
-- UPDATE syn_payment p
-- JOIN syn_invoice i ON p.Invoice_ID = i.Invoice_ID
-- SET p.Payment_Status = 'Paid', p.Amount = i.Total_Amount, p.Attempted_At = NOW()
-- WHERE p.Invoice_ID = ? AND p.Payment_Status <> 'Paid';
-- COMMIT;

-- Action 2: Apply a promo code to an invoice
-- (Discount applied to syn_invoice.Total_Amount; promo linked in syn_redeems so
--  derived Times_Used increments automatically.)
-- START TRANSACTION;
-- UPDATE syn_invoice
-- SET Total_Amount = ROUND(Total_Amount - (Total_Amount * ? / 100), 2)
-- WHERE Invoice_ID = ?;
-- UPDATE syn_redeems SET Promo_ID = ? WHERE Subscription_ID = ?;
-- COMMIT;

-- Action 3: Renew a subscription
-- START TRANSACTION;
-- UPDATE syn_subscription s
-- JOIN syn_subscription_plan sp ON s.Plan_ID = sp.Plan_ID
-- SET s.End_Date = DATE_ADD(s.End_Date, INTERVAL sp.Duration_Days DAY),
--     s.Cancelled_At = NULL
-- WHERE s.Subscription_ID = ?;
-- COMMIT;

-- Action 4: Cancel a subscription & release all active seats
-- START TRANSACTION;
-- UPDATE syn_subscription
-- SET Cancelled_At = NOW(), Auto_Renew = 0
-- WHERE Subscription_ID = ? AND Cancelled_At IS NULL;
-- UPDATE syn_seat_assignment
-- SET Released_At = NOW()
-- WHERE Subscription_ID = ? AND Released_At IS NULL;
-- COMMIT;

-- Action 5: Reassign a seat to another user (verify Available_Seats >= 0 / free seat rule)
-- START TRANSACTION;
-- UPDATE syn_seat_assignment
-- SET User_ID = ?, Assigned_At = NOW()
-- WHERE Seat_Assignment_ID = ? AND Released_At IS NULL;
-- COMMIT;

-- Action 6: Raise or lower plan prices by percentage (optional single Plan_Type)
-- START TRANSACTION;
-- UPDATE syn_subscription_plan
-- SET Price = ROUND(Price * (1 + ? / 100), 2)
-- WHERE (? = '' OR Plan_Type = ?);
-- COMMIT;

-- Action 7: Close a reading session
-- START TRANSACTION;
-- UPDATE syn_reading_session
-- SET End_Time = ?
-- WHERE Session_ID = ?;
-- COMMIT;

-- Action 8: Approve or reject a review (stored in MODERATION_ACTION.Action_Type)
-- START TRANSACTION;
-- UPDATE syn_moderation_action
-- SET Action_Type = ?, Reason = ?, Action_Time = NOW(), User_ID = ?
-- WHERE Review_ID = ?;
-- COMMIT;

-- Action 9: Resolve a takedown request
-- START TRANSACTION;
-- UPDATE syn_takedown_request
-- SET Request_Status = 'Resolved', Decided_At = NOW()
-- WHERE Takedown_ID = ? AND Request_Status = 'Open';
-- COMMIT;

-- Action 10: Close a security incident
-- START TRANSACTION;
-- UPDATE syn_incident
-- SET Status = 'Closed', Resolved_At = NOW()
-- WHERE Incident_ID = ? AND Status = 'Open';
-- COMMIT;

-- =============================================================================
-- PART 4: SIMPLE DELETE SYNONYMS & STATEMENTS (6 leaf tables, no child FKs)
-- =============================================================================
CREATE OR REPLACE VIEW syn_bookmark AS SELECT * FROM BOOKMARK;
CREATE OR REPLACE VIEW syn_favorite AS SELECT * FROM Favorite;
CREATE OR REPLACE VIEW syn_notification AS SELECT * FROM NOTIFICATION;
CREATE OR REPLACE VIEW syn_search_query AS SELECT * FROM SEARCH_QUERY;
CREATE OR REPLACE VIEW syn_resource_tag AS SELECT * FROM Resource_Tag;

-- D1: DELETE FROM syn_bookmark WHERE Bookmark_ID = ?;
-- D2: DELETE FROM syn_favorite WHERE User_ID = ? AND Resource_ID = ?;
-- D3: DELETE FROM syn_notification WHERE Notification_ID = ?;
-- D4: DELETE FROM syn_search_query WHERE Query_ID = ?;
-- D5: DELETE FROM syn_resource_tag WHERE Resource_ID = ? AND Tag_ID = ?;
-- D6: DELETE FROM syn_seat_assignment WHERE Seat_Assignment_ID = ?;
