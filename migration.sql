-- =============================================================================
-- E-Library Schema Migration Script (migration.sql)
-- Target Engine: MariaDB 11.8.6 / MySQL 8 compatible
-- Note: In MySQL/MariaDB, DDL statements (RENAME TABLE, ALTER TABLE, CREATE TABLE)
--       perform implicit commits. DML data copies are wrapped in transactions.
--       A full pre-migration dump was saved to:
--       /home/aclies/elibrary_backup_pre_migration/elibrary_pre_migration.sql
-- =============================================================================

USE `elibrary`;

-- -----------------------------------------------------------------------------
-- STEP 1: Rename 18 junction/relationship tables (columns & PKs unchanged)
-- -----------------------------------------------------------------------------
RENAME TABLE
    `APPLIES_TO`     TO `Promo_Plan`,
    `ASSIGNED_SEAT`  TO `Seat_Assignment`,
    `BELONGS_TO`     TO `Resource_Category`,
    `CONTAINS`       TO `Reading_List_Item`,
    `CONTRIBUTES_TO` TO `Resource_Author`,
    `COVERS`         TO `License_Coverage`,
    `EARNS`          TO `User_Achievement`,
    `FAVORITES`      TO `Favorite`,
    `FEATURES`       TO `Exhibition_Item`,
    `HAS_METADATA`   TO `Metadata_Value`,
    `HAS_PERMISSION` TO `Role_Permission`,
    `HELD_BY`        TO `Resource_Rights`,
    `IN_COLLECTION`  TO `Collection_Item`,
    `IN_LANGUAGE`    TO `Resource_Language`,
    `LINKED_TO`      TO `Incident_Vulnerability`,
    `SHARED_WITH`    TO `Reading_List_Share`,
    `TAGGED_WITH`    TO `Resource_Tag`,
    `UNLOCKS`        TO `Subscription_Collection`;

-- -----------------------------------------------------------------------------
-- STEP 2: DEPARTMENT gets surrogate PK Department_ID; update AFFILIATED_WITH
-- -----------------------------------------------------------------------------
-- 2a. Drop incoming composite FK from AFFILIATED_WITH
ALTER TABLE `AFFILIATED_WITH`
    DROP FOREIGN KEY `AFFILIATED_WITH_ibfk_2`;

-- 2b. Replace composite PK on DEPARTMENT with Department_ID AUTO_INCREMENT PK,
--     keeping Institution_ID as FK (indexed by leading column of UNIQUE key).
ALTER TABLE `DEPARTMENT`
    DROP PRIMARY KEY,
    ADD COLUMN `Department_ID` INT(11) NOT NULL AUTO_INCREMENT PRIMARY KEY FIRST,
    ADD UNIQUE KEY `uq_department_inst_name` (`Institution_ID`, `Dept_Name`);

-- 2c. Add Department_ID to AFFILIATED_WITH
ALTER TABLE `AFFILIATED_WITH`
    ADD COLUMN `Department_ID` INT(11) DEFAULT NULL AFTER `User_ID`;

-- 2d. Backfill Department_ID inside a transaction
START TRANSACTION;
UPDATE `AFFILIATED_WITH` aw
JOIN `DEPARTMENT` d
  ON aw.`Institution_ID` = d.`Institution_ID`
 AND aw.`Dept_Name` = d.`Dept_Name`
SET aw.`Department_ID` = d.`Department_ID`;
COMMIT;

-- 2e. Drop old composite columns/index from AFFILIATED_WITH and add new FK
ALTER TABLE `AFFILIATED_WITH`
    DROP INDEX `Institution_ID`,
    DROP COLUMN `Institution_ID`,
    DROP COLUMN `Dept_Name`,
    ADD KEY `idx_affiliated_department` (`Department_ID`),
    ADD CONSTRAINT `fk_affiliated_department`
        FOREIGN KEY (`Department_ID`) REFERENCES `DEPARTMENT` (`Department_ID`);

-- -----------------------------------------------------------------------------
-- STEP 3: Seat_Assignment gets surrogate PK Seat_Assignment_ID
-- Keep User_ID & Subscription_ID as FKs (add index for User_ID FK before PK drop)
-- -----------------------------------------------------------------------------
ALTER TABLE `Seat_Assignment`
    DROP PRIMARY KEY,
    ADD COLUMN `Seat_Assignment_ID` INT(11) NOT NULL AUTO_INCREMENT PRIMARY KEY FIRST,
    ADD KEY `idx_seat_assignment_user` (`User_ID`);

-- -----------------------------------------------------------------------------
-- STEP 4: Metadata_Value gets surrogate PK Metadata_Value_ID
-- Keep Resource_ID, Schema_ID, Field_Name FKs & Value (add index for Resource_ID)
-- -----------------------------------------------------------------------------
ALTER TABLE `Metadata_Value`
    DROP PRIMARY KEY,
    ADD COLUMN `Metadata_Value_ID` INT(11) NOT NULL AUTO_INCREMENT PRIMARY KEY FIRST,
    ADD KEY `idx_metadata_value_resource` (`Resource_ID`);

-- -----------------------------------------------------------------------------
-- STEP 5: Move Resource_Author.Contribution_Role into multivalued table
-- -----------------------------------------------------------------------------
-- Ensure Resource_Author has a UNIQUE index matching FK column order (Resource_ID, Author_ID)
ALTER TABLE `Resource_Author`
    ADD UNIQUE KEY `uq_resource_author_res_auth` (`Resource_ID`, `Author_ID`);

CREATE TABLE `Resource_Author_Contribution_Role` (
    `Resource_ID` INT(11) NOT NULL,
    `Author_ID` INT(11) NOT NULL,
    `Contribution_Role` VARCHAR(100) NOT NULL,
    PRIMARY KEY (`Resource_ID`, `Author_ID`, `Contribution_Role`),
    CONSTRAINT `fk_racr_resource_author`
        FOREIGN KEY (`Resource_ID`, `Author_ID`)
        REFERENCES `Resource_Author` (`Resource_ID`, `Author_ID`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_uca1400_ai_ci;

START TRANSACTION;
INSERT INTO `Resource_Author_Contribution_Role` (`Resource_ID`, `Author_ID`, `Contribution_Role`)
SELECT `Resource_ID`, `Author_ID`, `Contribution_Role`
FROM `Resource_Author`
WHERE `Contribution_Role` IS NOT NULL AND `Contribution_Role` <> '';
COMMIT;

ALTER TABLE `Resource_Author`
    DROP COLUMN `Contribution_Role`;

-- -----------------------------------------------------------------------------
-- STEP 6: 3NF splits — SKIPPED (all 5 already exist and are enforced by FKs)
--   a) CITY(City PK, Country)          -> already exists; INSTITUTION & PUBLISHER FK to CITY
--   b) CLAIMANT(Claimant_Email PK, ...) -> already exists; TAKEDOWN_REQUEST FK to CLAIMANT
--   c) PLAN_TYPE(Plan_Type PK, ...)     -> already exists; SUBSCRIPTION_PLAN FK to PLAN_TYPE
--   d) LICENSE_TYPE(License_Type PK, ..)-> already exists; LICENSE FK to LICENSE_TYPE
--   e) CVSS_RATING(CVSS_Score PK, ...)  -> already exists; VULNERABILITY FK to CVSS_RATING
-- -----------------------------------------------------------------------------
