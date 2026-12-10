-- ====================================================================
-- Disaster Rescue Management System (DRMS) - Sample Seed Data
-- File: drms_sample_data.sql
-- Description: Idempotent SQL script to seed comprehensive realistic
--              disaster management records across all system modules.
-- Safe to execute repeatedly without generating duplicate records.
-- ====================================================================

USE `drms`;

-- --------------------------------------------------------------------
-- 1. SCHEMA ALIGNMENT (Additive only - safe to re-run)
-- --------------------------------------------------------------------

-- Victims extra attributes
ALTER TABLE `victims` ADD COLUMN IF NOT EXISTS `gender` VARCHAR(20) DEFAULT 'Unspecified' AFTER `age`;
ALTER TABLE `victims` ADD COLUMN IF NOT EXISTS `contact_number` VARCHAR(30) NULL AFTER `gender`;
ALTER TABLE `victims` ADD COLUMN IF NOT EXISTS `family_members` INT DEFAULT 1 AFTER `location`;
ALTER TABLE `victims` ADD COLUMN IF NOT EXISTS `disaster_type` VARCHAR(100) DEFAULT 'Flood' AFTER `emergency_type`;
ALTER TABLE `victims` ADD COLUMN IF NOT EXISTS `injury_severity` VARCHAR(50) DEFAULT 'Moderate' AFTER `condition_status`;
ALTER TABLE `victims` MODIFY COLUMN `priority` VARCHAR(30) NOT NULL DEFAULT 'Medium';
ALTER TABLE `victims` MODIFY COLUMN `status` VARCHAR(50) NOT NULL DEFAULT 'Awaiting Rescue';

-- Emergency requests extra attributes
ALTER TABLE `emergency_requests` ADD COLUMN IF NOT EXISTS `people_count` INT DEFAULT 1 AFTER `priority`;
ALTER TABLE `emergency_requests` ADD COLUMN IF NOT EXISTS `assigned_team` VARCHAR(100) DEFAULT NULL AFTER `description`;
ALTER TABLE `emergency_requests` MODIFY COLUMN `priority` VARCHAR(30) NOT NULL DEFAULT 'Medium';
ALTER TABLE `emergency_requests` MODIFY COLUMN `status` VARCHAR(50) NOT NULL DEFAULT 'Pending';

-- Rescue teams extra attributes
ALTER TABLE `rescue_teams` ADD COLUMN IF NOT EXISTS `contact_number` VARCHAR(30) DEFAULT NULL AFTER `specialization`;
ALTER TABLE `rescue_teams` ADD COLUMN IF NOT EXISTS `assigned_emergency` VARCHAR(150) DEFAULT NULL AFTER `location`;
ALTER TABLE `rescue_teams` ADD COLUMN IF NOT EXISTS `completed_missions` INT DEFAULT 0 AFTER `assigned_emergency`;
ALTER TABLE `rescue_teams` MODIFY COLUMN `status` VARCHAR(50) NOT NULL DEFAULT 'Available';

-- Resources extra attributes
ALTER TABLE `resources` ADD COLUMN IF NOT EXISTS `category` VARCHAR(50) DEFAULT 'General' AFTER `resource_name`;
ALTER TABLE `resources` ADD COLUMN IF NOT EXISTS `required_quantity` INT DEFAULT 0 AFTER `quantity`;
ALTER TABLE `resources` ADD COLUMN IF NOT EXISTS `resource_condition` VARCHAR(50) DEFAULT 'Good' AFTER `storage_location`;
ALTER TABLE `resources` ADD COLUMN IF NOT EXISTS `allocation_status` VARCHAR(50) DEFAULT 'Available' AFTER `availability`;

-- Rescue operations table for persistent completed mission records
CREATE TABLE IF NOT EXISTS `rescue_operations` (
  `id` INT AUTO_INCREMENT PRIMARY KEY,
  `operation_code` VARCHAR(30) UNIQUE NOT NULL,
  `victim_code` VARCHAR(30) NULL,
  `team_code` VARCHAR(30) NULL,
  `disaster_type` VARCHAR(100) NOT NULL,
  `location` VARCHAR(150) NOT NULL,
  `start_time` DATETIME NOT NULL,
  `completion_time` DATETIME NOT NULL,
  `people_rescued` INT NOT NULL DEFAULT 1,
  `status` VARCHAR(50) NOT NULL DEFAULT 'Completed',
  `resources_used` VARCHAR(255) NULL,
  `outcome` VARCHAR(50) NOT NULL DEFAULT 'Successful',
  `notes` TEXT NULL,
  `created_at` TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  INDEX (`victim_code`),
  INDEX (`team_code`),
  CONSTRAINT `fk_op_victim` FOREIGN KEY (`victim_code`) REFERENCES `victims`(`victim_code`) ON DELETE SET NULL ON UPDATE CASCADE,
  CONSTRAINT `fk_op_team` FOREIGN KEY (`team_code`) REFERENCES `rescue_teams`(`team_code`) ON DELETE SET NULL ON UPDATE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

-- Clean initial legacy empty codes if any
UPDATE `victims` SET `victim_code` = 'VIC0001', `gender` = 'Male', `family_members` = 3, `disaster_type` = 'Flood', `injury_severity` = 'Moderate', `condition_status` = 'Stable fracture', `status` = 'Hospitalised' WHERE `id` = 1 AND (`victim_code` = '' OR `victim_code` IS NULL OR `victim_code` = 'VIC0001');
UPDATE `rescue_teams` SET `team_code` = 'TEAM0001', `contact_number` = '+91 94471 20101', `location` = 'Thrissur Base', `assigned_emergency` = 'REQ0001', `completed_missions` = 14, `status` = 'Available', `availability` = 'Available' WHERE `id` = 1 AND (`team_code` = '' OR `team_code` IS NULL OR `team_code` = 'TEAM0001');
UPDATE `resources` SET `resource_code` = 'RES0001', `category` = 'Rescue Equipment', `quantity` = 8, `required_quantity` = 15, `storage_location` = 'Kannur Rescue Station', `resource_condition` = 'Good', `allocation_status` = 'Allocated' WHERE `id` = 1 AND (`resource_code` = '' OR `resource_code` IS NULL OR `resource_code` = 'RES0001');
UPDATE `emergency_requests` SET `request_code` = 'REQ0001', `victim_code` = 'VIC0001', `people_count` = 4, `assigned_team` = 'TEAM0001', `status` = 'In Progress' WHERE `id` = 1 AND (`request_code` = '' OR `request_code` IS NULL OR `request_code` = 'REQ0001');

-- --------------------------------------------------------------------
-- 2. VICTIM RECORDS (VIC0001 - VIC0030)
-- --------------------------------------------------------------------
INSERT INTO `victims`
(`victim_code`, `name`, `age`, `gender`, `phone`, `location`, `family_members`, `condition_status`, `injury_severity`, `emergency_type`, `disaster_type`, `priority`, `status`, `created_at`)
VALUES
('VIC0002', 'Aarav Sharma', 34, 'Male', '+91 98201 11002', 'Riverbank Sector 4, Aluva', 4, 'Severe dehydration & hypothermia', 'Severe', 'Flood', 'Flood', 'Critical', 'Critical', '2026-10-02 08:30:00'),
('VIC0003', 'Priya Nair', 28, 'Female', '+91 98470 22003', 'Meppadi Hill Slope, Wayanad', 3, 'Compound leg fracture', 'Severe', 'Landslide', 'Landslide', 'High', 'Hospitalised', '2026-10-03 11:15:00'),
('VIC0004', 'Rohan Sen', 45, 'Male', '+91 98311 33004', 'Puri Coastal Settlement, Odisha', 5, 'Head laceration & contusion', 'Moderate', 'Cyclone', 'Cyclone', 'High', 'Rescued', '2026-10-05 14:00:00'),
('VIC0005', 'Sunita Deshmukh', 52, 'Female', '+91 98220 44005', 'Old Basti Ward 7, Bhuj', 2, 'Crush injury to left arm', 'Critical', 'Earthquake', 'Earthquake', 'Critical', 'Critical', '2026-10-07 09:45:00'),
('VIC0006', 'Kavita Reddy', 31, 'Female', '+91 98480 55006', 'Krishna River Basin, Vijayawada', 4, 'Minor cuts & shock', 'Minor', 'Flood', 'Flood', 'Medium', 'Rescued', '2026-10-09 16:20:00'),
('VIC0007', 'Manish Verma', 39, 'Male', '+91 98110 66007', 'Chamoli Upper Valley, Joshimath', 6, 'Trapped under roof rubble', 'Severe', 'Landslide', 'Landslide', 'Critical', 'Rescue in Progress', '2026-10-10 10:10:00'),
('VIC0008', 'Deepa Joshi', 24, 'Female', '+91 98901 77008', 'Kuttanad Waterlogged Zone, Alappuzha', 3, 'Acute asthma & water ingestion', 'Moderate', 'Flood', 'Flood', 'High', 'Awaiting Rescue', '2026-10-12 18:00:00'),
('VIC0009', 'Vikram Rathore', 62, 'Male', '+91 94140 88009', 'Paradeep Port Colony, Jagatsinghpur', 2, 'Chest trauma and hypothermia', 'Severe', 'Cyclone', 'Cyclone', 'High', 'Hospitalised', '2026-10-14 07:40:00'),
('VIC0010', 'Ananya Banerjee', 19, 'Female', '+91 98300 99010', 'Teesta Lowland Sector, Jalpaiguri', 1, 'Exhaustion & mild fever', 'Minor', 'Flood', 'Flood', 'Low', 'Rescued', '2026-10-15 13:25:00'),
('VIC0011', 'Harish Patel', 47, 'Male', '+91 98250 10011', 'Anjar Market Square, Kutch', 5, 'Pelvic injury & shock', 'Critical', 'Earthquake', 'Earthquake', 'Critical', 'Hospitalised', '2026-10-17 20:30:00'),
('VIC0012', 'Fatima Sheikh', 36, 'Female', '+91 98920 11012', 'Chiplun Vashishti River Bank', 4, 'Dehydration & foot injury', 'Moderate', 'Flood', 'Flood', 'High', 'Awaiting Rescue', '2026-10-19 09:15:00'),
('VIC0013', 'Rajeshwari Pillai', 58, 'Female', '+91 94473 12013', 'Munnar Gap Road Sector 3', 2, 'Hypothermia & multiple abrasions', 'Moderate', 'Landslide', 'Landslide', 'Medium', 'Rescued', '2026-10-21 15:45:00'),
('VIC0014', 'Gautam Das', 29, 'Male', '+91 94350 13014', 'Majuli Island River Edge, Assam', 6, 'Stable, stranded on terrace', 'None', 'Flood', 'Flood', 'Medium', 'Rescue in Progress', '2026-10-23 11:00:00'),
('VIC0015', 'Meenakshi Sundaram', 41, 'Female', '+91 98400 14015', 'Nagapattinam Coast Block C', 3, 'Punctured wound on foot', 'Moderate', 'Cyclone', 'Cyclone', 'Medium', 'Rescued', '2026-10-24 17:30:00'),
('VIC0016', 'Suresh Kulkarni', 67, 'Male', '+91 98231 15016', 'Killari Earthquake Memorial Zone', 1, 'Heart condition & severe trauma', 'Critical', 'Earthquake', 'Earthquake', 'Critical', 'Critical', '2026-10-26 08:20:00'),
('VIC0017', 'Zoya Akhtar', 22, 'Female', '+91 98190 16017', 'Cuttack Mahanadi Embankment', 3, 'Mild hypothermia', 'Minor', 'Flood', 'Flood', 'Low', 'Rescued', '2026-10-27 12:10:00'),
('VIC0018', 'Tenzing Norbu', 33, 'Male', '+91 94360 17018', 'North Sikkim Valley Road', 2, 'Frostbite & ankle sprain', 'Moderate', 'Landslide', 'Landslide', 'High', 'Awaiting Rescue', '2026-10-28 16:50:00'),
('VIC0019', 'Lakshmi Narayanan', 50, 'Female', '+91 94440 18019', 'Machilipatnam Coastal Hamlet', 4, 'Dehydration & trauma', 'Moderate', 'Cyclone', 'Cyclone', 'High', 'Rescue in Progress', '2026-10-30 10:40:00'),
('VIC0020', 'Amitav Ghosh', 43, 'Male', '+91 98310 19020', 'Sundarbans Delta Island 5', 5, 'Exhaustion & water shortages', 'Minor', 'Cyclone', 'Cyclone', 'Medium', 'Awaiting Rescue', '2026-11-01 07:15:00'),
('VIC0021', 'Geeta Rawat', 37, 'Female', '+91 98970 20021', 'Uttarkashi Gangotri Highway', 4, 'Shoulder dislocation & cuts', 'Moderate', 'Landslide', 'Landslide', 'High', 'Hospitalised', '2026-11-02 13:00:00'),
('VIC0022', 'Mohammed Farooq', 55, 'Male', '+91 94190 21022', 'Jhelum Riverfront, Srinagar', 3, 'Diabetic distress & stranded', 'Severe', 'Flood', 'Flood', 'Critical', 'Awaiting Rescue', '2026-11-03 14:45:00'),
('VIC0023', 'Divya Menon', 26, 'Female', '+91 98471 22023', 'Chalakudy Riverbank Zone B', 2, 'Minor contusions', 'Minor', 'Flood', 'Flood', 'Low', 'Rescued', '2026-11-04 11:20:00'),
('VIC0024', 'Ramesh Chand', 60, 'Male', '+91 94180 23024', 'Shimla Ridge Road Sector 9', 2, 'Spinal injury suspicion', 'Critical', 'Landslide', 'Landslide', 'Critical', 'Critical', '2026-11-05 09:30:00'),
('VIC0025', 'Swati Kadam', 32, 'Female', '+91 98210 24025', 'Mahad Flood Zone, Raigad', 4, 'High fever & dehydration', 'Moderate', 'Flood', 'Flood', 'High', 'Rescue in Progress', '2026-11-06 18:15:00'),
('VIC0026', 'Binoy Barman', 48, 'Male', '+91 94351 25026', 'Dhubri Brahmaputra Sandbar', 7, 'Stranded with infants', 'Severe', 'Flood', 'Flood', 'High', 'Awaiting Rescue', '2026-11-07 10:00:00'),
('VIC0027', 'Sarojini Devi', 71, 'Female', '+91 94370 26027', 'Gopalpur Seaside Colony', 1, 'Mobility impaired & breathless', 'Critical', 'Cyclone', 'Cyclone', 'Critical', 'Hospitalised', '2026-11-08 15:40:00'),
('VIC0028', 'Arjun Negi', 27, 'Male', '+91 98971 27028', 'Rudraprayag Alaknanda Bank', 3, 'Fractured clavicle', 'Moderate', 'Landslide', 'Landslide', 'High', 'Rescued', '2026-11-09 12:20:00'),
('VIC0029', 'Nandini Rao', 40, 'Female', '+91 98450 28029', 'Karwar Kali River Delta', 4, 'Exhaustion & skin infections', 'Minor', 'Flood', 'Flood', 'Medium', 'Rescued', '2026-11-10 16:30:00'),
('VIC0030', 'Kishore Bhatt', 53, 'Male', '+91 98240 29030', 'Bhuj East Industrial Outer', 3, 'Severe burns & smoke inhalation', 'Critical', 'Earthquake', 'Earthquake', 'Critical', 'Critical', '2026-11-11 08:50:00')
ON DUPLICATE KEY UPDATE
`name`=VALUES(`name`), `age`=VALUES(`age`), `gender`=VALUES(`gender`), `phone`=VALUES(`phone`), `location`=VALUES(`location`),
`family_members`=VALUES(`family_members`), `condition_status`=VALUES(`condition_status`), `injury_severity`=VALUES(`injury_severity`),
`emergency_type`=VALUES(`emergency_type`), `disaster_type`=VALUES(`disaster_type`), `priority`=VALUES(`priority`), `status`=VALUES(`status`);

-- --------------------------------------------------------------------
-- 3. RESCUE TEAMS (TEAM0001 - TEAM0015)
-- --------------------------------------------------------------------
INSERT INTO `rescue_teams`
(`team_code`, `team_name`, `leader_name`, `members_count`, `specialization`, `contact_number`, `status`, `members`, `location`, `assigned_emergency`, `completed_missions`, `availability`, `created_at`)
VALUES
('TEAM0002', 'Garuda NDRF 04 Battalion', 'Cmdt. Rajesh Batra', 14, 'Flood Rescue', '+91 94470 31002', 'Available', 14, 'Aluva Riverfront Depot', 'REQ0002', 22, 'Available', '2026-09-26 08:00:00'),
('TEAM0003', 'Sahyadri Mountain Quick Response', 'Capt. Nitin Salve', 10, 'Landslide Rescue', '+91 94220 31003', 'Deployed', 10, 'Wayanad Meppadi Hillside', 'REQ0003', 18, 'Busy', '2026-09-27 09:30:00'),
('TEAM0004', 'Eastern Coast Cyclone Response', 'Maj. Subhashini Rao', 12, 'Search and Recovery', '+91 94370 31004', 'Available', 12, 'Puri Disaster Center', 'REQ0004', 15, 'Available', '2026-09-28 10:15:00'),
('TEAM0005', 'Dhanvantari Medical Rapid Response', 'Dr. Aakash Kulkarni', 8, 'Medical Assistance', '+91 98221 31005', 'Deployed', 8, 'Bhuj General Hospital Post', 'REQ0005', 31, 'Busy', '2026-09-29 11:00:00'),
('TEAM0006', 'Agni Fire & Technical Rescue', 'Chief Off. Balram Singh', 11, 'Fire and Safety', '+91 98110 31006', 'Available', 11, 'Joshimath Forward Base', 'REQ0007', 19, 'Available', '2026-09-30 07:45:00'),
('TEAM0007', 'Air Evac & Heli-Support Wing', 'Squad. Ldr. Tanya Roy', 6, 'Emergency Transportation', '+91 98311 31007', 'Available', 6, 'Kochi Naval Air Enclave', 'REQ0008', 27, 'Available', '2026-10-01 12:20:00'),
('TEAM0008', 'Kalinga Sea & Coastal Lifeguards', 'Chief Diver Manoranjan Jena', 9, 'Flood Rescue', '+91 94380 31008', 'Deployed', 9, 'Paradeep Harbor Dock', 'REQ0009', 12, 'Busy', '2026-10-02 14:10:00'),
('TEAM0009', 'Himalayan High Altitude Task Force', 'Subedar Major Dorjee Sherpa', 8, 'Landslide Rescue', '+91 94361 31009', 'Available', 8, 'Uttarkashi Mountain Base', 'REQ0018', 16, 'Available', '2026-10-03 15:30:00'),
('TEAM0010', 'Sanjeevani Trauma & Paramedics', 'Dr. Shalini Nambiar', 7, 'Medical Assistance', '+91 98472 31010', 'Available', 7, 'Alappuzha Medical Camp', 'REQ0012', 24, 'Available', '2026-10-04 16:00:00'),
('TEAM0011', 'Konkan Water Inundation Unit', 'Inspector Sanjay Parab', 10, 'Flood Rescue', '+91 98232 31011', 'Deployed', 10, 'Chiplun Flood Outpost', 'REQ0013', 11, 'Busy', '2026-10-05 17:15:00'),
('TEAM0012', 'Brahmaputra Amphibious Corps', 'Capt. Jitu Hazarika', 12, 'Flood Rescue', '+91 94352 31012', 'Available', 12, 'Guwahati Port Depot', 'REQ0014', 29, 'Available', '2026-10-06 08:45:00'),
('TEAM0013', 'Nilgiri Heavy Earthmover & Rescue', 'Er. Pradeep Nair', 6, 'Search and Recovery', '+91 94441 31013', 'Available', 6, 'Ooty Municipal Station', 'REQ0021', 9, 'Available', '2026-10-07 10:20:00'),
('TEAM0014', 'Deccan Heavy Extrication Squad', 'Capt. Vikram Patil', 9, 'Search and Recovery', '+91 98223 31014', 'Deployed', 9, 'Latur Relief Hub', 'REQ0016', 17, 'Busy', '2026-10-08 11:40:00'),
('TEAM0015', 'Coromandel Evacuation Flotilla', 'Commander R. Selvam', 15, 'Emergency Transportation', '+91 98401 31015', 'Available', 15, 'Chennai South Marine Depot', 'REQ0019', 23, 'Available', '2026-10-09 13:10:00')
ON DUPLICATE KEY UPDATE
`team_name`=VALUES(`team_name`), `leader_name`=VALUES(`leader_name`), `members_count`=VALUES(`members_count`),
`specialization`=VALUES(`specialization`), `contact_number`=VALUES(`contact_number`), `status`=VALUES(`status`),
`members`=VALUES(`members`), `location`=VALUES(`location`), `assigned_emergency`=VALUES(`assigned_emergency`),
`completed_missions`=VALUES(`completed_missions`), `availability`=VALUES(`availability`);

-- --------------------------------------------------------------------
-- 4. EMERGENCY REQUESTS (REQ0001 - REQ0025)
-- --------------------------------------------------------------------
INSERT INTO `emergency_requests`
(`request_code`, `requester_name`, `victim_code`, `location`, `emergency_type`, `priority`, `people_count`, `description`, `assigned_team`, `status`, `created_at`)
VALUES
('REQ0002', 'Aarav Sharma', 'VIC0002', 'Riverbank Sector 4, Aluva', 'Flood', 'Critical', 4, 'Water level breached second floor. Elderly resident with stroke requires immediate boat extraction.', 'TEAM0002', 'In Progress', '2026-10-02 08:45:00'),
('REQ0003', 'Priya Nair', 'VIC0003', 'Meppadi Hill Slope, Wayanad', 'Landslide', 'Critical', 3, 'Massive mudslide blocked house entrance. Resident has compound leg fracture.', 'TEAM0003', 'Assigned', '2026-10-03 11:30:00'),
('REQ0004', 'Rohan Sen', 'VIC0004', 'Puri Coastal Settlement, Odisha', 'Cyclone', 'High', 5, 'Tin roof blew away in cyclone gusts - family sheltering under masonry stairwell.', 'TEAM0004', 'Completed', '2026-10-05 14:15:00'),
('REQ0005', 'Sunita Deshmukh', 'VIC0005', 'Old Basti Ward 7, Bhuj', 'Earthquake', 'Critical', 2, 'Building wall collapsed. Two people trapped under reinforced lintel beam.', 'TEAM0005', 'In Progress', '2026-10-07 10:00:00'),
('REQ0006', 'Kavita Reddy', 'VIC0006', 'Krishna River Basin, Vijayawada', 'Flood', 'Medium', 4, 'House surrounded by 4ft water. Food supplies exhausted since yesterday.', 'TEAM0002', 'Completed', '2026-10-09 16:35:00'),
('REQ0007', 'Manish Verma', 'VIC0007', 'Chamoli Upper Valley, Joshimath', 'Landslide', 'Critical', 6, 'Rockfall severed access road. 6 villagers stranded with diminishing oxygen in cellar.', 'TEAM0006', 'In Progress', '2026-10-10 10:30:00'),
('REQ0008', 'Deepa Joshi', 'VIC0008', 'Kuttanad Waterlogged Zone, Alappuzha', 'Flood', 'High', 3, 'House submerged in paddy overflow. Patient running high fever with asthma attack.', 'TEAM0007', 'Pending', '2026-10-12 18:20:00'),
('REQ0009', 'Vikram Rathore', 'VIC0009', 'Paradeep Port Colony, Jagatsinghpur', 'Cyclone', 'High', 2, 'Fisherman cottage destroyed by storm surge. Immediate trauma bandage needed.', 'TEAM0008', 'Completed', '2026-10-14 08:00:00'),
('REQ0010', 'Ananya Banerjee', 'VIC0010', 'Teesta Lowland Sector, Jalpaiguri', 'Flood', 'Low', 1, 'Water entered courtyard. Requesting dry rations and drinking water jerrycans.', 'TEAM0012', 'Completed', '2026-10-15 13:40:00'),
('REQ0011', 'Harish Patel', 'VIC0011', 'Anjar Market Square, Kutch', 'Earthquake', 'Critical', 5, 'Two-storey shoplot collapsed. Cries heard from basement cavity.', 'TEAM0005', 'In Progress', '2026-10-17 20:50:00'),
('REQ0012', 'Fatima Sheikh', 'VIC0012', 'Chiplun Vashishti River Bank', 'Flood', 'High', 4, 'Flash flood current too strong for swimming. Stranded on water tank platform.', 'TEAM0010', 'Pending', '2026-10-19 09:30:00'),
('REQ0013', 'Rajeshwari Pillai', 'VIC0013', 'Munnar Gap Road Sector 3', 'Landslide', 'Medium', 2, 'Tea estate staff quarters partially buried by scree slope. Safe on porch.', 'TEAM0011', 'Completed', '2026-10-21 16:00:00'),
('REQ0014', 'Gautam Das', 'VIC0014', 'Majuli Island River Edge, Assam', 'Flood', 'Medium', 6, 'Floodwaters rising 2 inches per hour. Cattle and family isolated on elevated chulha.', 'TEAM0012', 'Assigned', '2026-10-23 11:20:00'),
('REQ0015', 'Meenakshi Sundaram', 'VIC0015', 'Nagapattinam Coast Block C', 'Cyclone', 'Medium', 3, 'Tsunami-warning siren prompted evacuation - family needs transport to cyclone shelter.', 'TEAM0015', 'Completed', '2026-10-24 17:50:00'),
('REQ0016', 'Suresh Kulkarni', 'VIC0016', 'Killari Earthquake Memorial Zone', 'Earthquake', 'Critical', 1, 'Ceiling slab collapsed on bed. Survivor conscious but trapped beneath rubble.', 'TEAM0014', 'Assigned', '2026-10-26 08:40:00'),
('REQ0017', 'Zoya Akhtar', 'VIC0017', 'Cuttack Mahanadi Embankment', 'Flood', 'Low', 3, 'Breach in canal caused localized waterlogging. Rations requested.', 'TEAM0004', 'Completed', '2026-10-27 12:30:00'),
('REQ0018', 'Tenzing Norbu', 'VIC0018', 'North Sikkim Valley Road', 'Landslide', 'High', 2, 'Boulder slide crushed vehicle bonnet. Passengers alive, need winch evacuation.', 'TEAM0009', 'Pending', '2026-10-28 17:10:00'),
('REQ0019', 'Lakshmi Narayanan', 'VIC0019', 'Machilipatnam Coastal Hamlet', 'Cyclone', 'High', 4, 'High tide inundating village road. 4 family members including toddler stranded.', 'TEAM0015', 'Assigned', '2026-10-30 11:00:00'),
('REQ0020', 'Amitav Ghosh', 'VIC0020', 'Sundarbans Delta Island 5', 'Cyclone', 'Medium', 5, 'Embankment breach flooded village ponds with salt water. Urgent drinking water needed.', 'TEAM0004', 'Pending', '2026-11-01 07:30:00'),
('REQ0021', 'Geeta Rawat', 'VIC0021', 'Uttarkashi Gangotri Highway', 'Landslide', 'High', 4, 'Debris flow engulfed tourist vehicle. 4 occupants injured, need ambulance evacuation.', 'TEAM0013', 'Completed', '2026-11-02 13:20:00'),
('REQ0022', 'Mohammed Farooq', 'VIC0022', 'Jhelum Riverfront, Srinagar', 'Flood', 'Critical', 3, 'Ground floor submerged. Diabetics medication lost in floodwaters.', 'TEAM0002', 'Pending', '2026-11-03 15:00:00'),
('REQ0023', 'Divya Menon', 'VIC0023', 'Chalakudy Riverbank Zone B', 'Flood', 'Low', 2, 'Shallow flooding in ground floor, power disconnected. Requesting torches and food.', 'TEAM0001', 'Completed', '2026-11-04 11:40:00'),
('REQ0024', 'Ramesh Chand', 'VIC0024', 'Shimla Ridge Road Sector 9', 'Landslide', 'Critical', 2, 'Retaining wall collapsed on wooden cottage. Suspected back injury.', 'TEAM0003', 'Assigned', '2026-11-05 09:50:00'),
('REQ0025', 'Swati Kadam', 'VIC0025', 'Mahad Flood Zone, Raigad', 'Flood', 'High', 4, 'Savitri river overflowed into market chawl. 4 people trapped on mezzanine floor.', 'TEAM0011', 'In Progress', '2026-11-06 18:30:00')
ON DUPLICATE KEY UPDATE
`requester_name`=VALUES(`requester_name`), `victim_code`=VALUES(`victim_code`), `location`=VALUES(`location`),
`emergency_type`=VALUES(`emergency_type`), `priority`=VALUES(`priority`), `people_count`=VALUES(`people_count`),
`description`=VALUES(`description`), `assigned_team`=VALUES(`assigned_team`), `status`=VALUES(`status`);

-- --------------------------------------------------------------------
-- 5. RESOURCES (RES0001 - RES0025)
-- --------------------------------------------------------------------
INSERT INTO `resources`
(`resource_code`, `resource_name`, `category`, `quantity`, `required_quantity`, `unit`, `storage_location`, `resource_condition`, `location`, `availability`, `allocation_status`, `created_at`)
VALUES
('RES0002', 'Bottled Drinking Water (20L Cans)', 'Water & Sanitation', 120, 250, 'Cans', 'Aluva Regional Relief Warehouse', 'Good', 'Aluva Depot', 'Available', 'Partially Allocated', '2026-09-26 09:00:00'),
('RES0003', 'Ready-to-Eat Food Packets (MRE)', 'Rations', 850, 1500, 'Packets', 'Central Civil Supplies Depot, Kochi', 'Good', 'Kochi Warehouse', 'Available', 'Allocated', '2026-09-27 10:30:00'),
('RES0004', 'Comprehensive First-Aid Trauma Kits', 'Medical', 45, 80, 'Kits', 'District Medical Hospital, Thrissur', 'Good', 'Thrissur Health Hub', 'Available', 'Available', '2026-09-28 11:15:00'),
('RES0005', 'Emergency Antibiotics & Antiseptics', 'Medical', 300, 500, 'Vials', 'Kalamassery Medical College Store', 'Good', 'Ernakulam Hub', 'Available', 'Allocated', '2026-09-29 12:00:00'),
('RES0006', 'Inflatable Rescue Boats (40HP OBM)', 'Rescue Equipment', 6, 12, 'Boats', 'Kochi Naval Coast Guard Base', 'Operational', 'Kochi Coast Base', 'Available', 'Allocated', '2026-09-30 08:30:00'),
('RES0007', 'Solas Approved Life Jackets', 'Rescue Equipment', 140, 200, 'Units', 'Kannur District Marine Outpost', 'Good', 'Kannur Outpost', 'Available', 'Partially Allocated', '2026-10-01 14:20:00'),
('RES0008', 'Woolen Thermal Blankets', 'Shelter & Comfort', 400, 600, 'Pieces', 'Wayanad Red Cross Storehouse', 'Good', 'Kalpetta Relief Camp', 'Available', 'Allocated', '2026-10-02 09:40:00'),
('RES0009', 'Heavy Duty Waterproof Tarpaulins (24x18ft)', 'Shelter & Comfort', 180, 250, 'Rolls', 'Palakkad Disaster Relief Godown', 'Good', 'Palakkad Godown', 'Available', 'Available', '2026-10-03 15:10:00'),
('RES0010', 'Portable Oxygen Cylinders (10L)', 'Medical', 18, 50, 'Cylinders', 'Kozhikode Medical College Depot', 'Operational', 'Kozhikode Depot', 'Available', 'Critical Shortage', '2026-10-04 16:30:00'),
('RES0011', '4x4 Emergency Evacuation Ambulances', 'Logistics & Vehicles', 5, 8, 'Vehicles', 'Ernakulam Disaster Response Center', 'Operational', 'Kochi City Center', 'Available', 'Allocated', '2026-10-05 11:00:00'),
('RES0012', 'Hydraulic Cutters & Spreaders (Jaws of Life)', 'Rescue Equipment', 4, 6, 'Sets', 'Aluva Fire & Rescue Headquarters', 'Operational', 'Aluva HQ', 'Available', 'Reserved', '2026-10-06 13:45:00'),
('RES0013', 'High-Discharge Submersible Pumps (50HP)', 'Rescue Equipment', 8, 15, 'Pumps', 'Chalakudy Irrigation Sub-division', 'Needs Maintenance', 'Chalakudy Outpost', 'Available', 'Low Stock', '2026-10-07 10:15:00'),
('RES0014', 'Satellite Handset Phones (Iridium)', 'Logistics & Vehicles', 10, 15, 'Handsets', 'State Emergency Operation Center', 'Operational', 'Thiruvananthapuram SEOC', 'Available', 'Allocated', '2026-10-08 14:00:00'),
('RES0015', 'High-Intensity Search Beacons & Torches', 'Rescue Equipment', 95, 120, 'Units', 'Wayanad Fire Station, Sultan Bathery', 'Good', 'Bathery Fire Station', 'Available', 'Available', '2026-10-09 17:30:00'),
('RES0016', 'Water Purification Chlorine Tablets', 'Water & Sanitation', 5000, 8000, 'Strips', 'Malappuram Public Health Lab', 'Good', 'Manjeri Health Center', 'Available', 'Available', '2026-10-10 09:20:00'),
('RES0017', 'Family Disaster Shelters / Canvas Tents', 'Shelter & Comfort', 35, 60, 'Tents', 'Kottayam Revenue Divisional Office', 'Good', 'Kottayam RDO Yard', 'Available', 'Allocated', '2026-10-11 11:45:00'),
('RES0018', 'Infant Nutrition & Baby Care Kits', 'Rations', 120, 200, 'Kits', 'Anganwadi Central Store, Thrissur', 'Good', 'Thrissur Warehouse', 'Available', 'Allocated', '2026-10-12 15:15:00'),
('RES0019', 'IV Fluid Saline (DNS / RL 500ml)', 'Medical', 600, 1000, 'Bottles', 'General Hospital Ernakulam Pharmacy', 'Good', 'Ernakulam Pharmacy', 'Available', 'Available', '2026-10-13 10:00:00'),
('RES0020', 'Heavy Duty Static Winch Climbing Ropes (100m)', 'Rescue Equipment', 25, 40, 'Coils', 'Meppadi Volunteer Center', 'Good', 'Meppadi Center', 'Available', 'Allocated', '2026-10-14 12:40:00'),
('RES0021', 'Portable Diesel Power Generators (5 kVA)', 'Logistics & Vehicles', 7, 14, 'Generators', 'KSEB Electrical Substation Yard, Aluva', 'Operational', 'Aluva Yard', 'Available', 'Low Stock', '2026-10-15 16:10:00'),
('RES0022', 'Sterile Surgical Trauma Dressing Packs', 'Medical', 150, 300, 'Packs', 'Wayanad District Medical Office', 'Good', 'Kalpetta DMO', 'Available', 'Partially Allocated', '2026-10-16 09:30:00'),
('RES0023', 'Petrol Concrete Breakers & Chainsaws', 'Rescue Equipment', 6, 10, 'Units', 'PWD Machinery Yard, Kozhikode', 'Operational', 'Kozhikode PWD Yard', 'Available', 'Reserved', '2026-10-17 14:50:00'),
('RES0024', 'Thermal Imaging Surveillance Drones', 'Logistics & Vehicles', 3, 6, 'Drones', 'Kerala Police Telecommunication HQ', 'Operational', 'Thiruvananthapuram HQ', 'Available', 'Critical Shortage', '2026-10-18 11:20:00'),
('RES0025', 'Foldable Field Stretcher Trolleys', 'Medical', 30, 50, 'Stretchers', 'St. James Hospital Ground Depot, Chalakudy', 'Good', 'Chalakudy Depot', 'Available', 'Allocated', '2026-10-19 13:00:00')
ON DUPLICATE KEY UPDATE
`resource_name`=VALUES(`resource_name`), `category`=VALUES(`category`), `quantity`=VALUES(`quantity`),
`required_quantity`=VALUES(`required_quantity`), `unit`=VALUES(`unit`), `storage_location`=VALUES(`storage_location`),
`resource_condition`=VALUES(`resource_condition`), `location`=VALUES(`location`), `availability`=VALUES(`availability`),
`allocation_status`=VALUES(`allocation_status`);

-- --------------------------------------------------------------------
-- 6. RESCUE OPERATIONS (OP0001 - OP0022)
-- --------------------------------------------------------------------
INSERT INTO `rescue_operations`
(`operation_code`, `victim_code`, `team_code`, `disaster_type`, `location`, `start_time`, `completion_time`, `people_rescued`, `resources_used`, `outcome`, `notes`)
VALUES
('OP0001', 'VIC0001', 'TEAM0001', 'Flood', 'Chelakkara Sector, Thrissur', '2026-09-25 09:40:00', '2026-09-25 12:15:00', 3, '2 Rescue Boats, 6 Life Jackets', 'Successful', 'All 3 occupants safely brought to elevated shelter.'),
('OP0002', 'VIC0004', 'TEAM0004', 'Cyclone', 'Puri Coastal Settlement, Odisha', '2026-10-05 14:30:00', '2026-10-05 17:00:00', 5, '4x4 Emergency Vehicle, Blankets, Trauma Kit', 'Successful', 'Family relocated to cyclone shelter - lacerations treated on-site.'),
('OP0003', 'VIC0006', 'TEAM0002', 'Flood', 'Krishna River Basin, Vijayawada', '2026-10-09 16:45:00', '2026-10-09 19:30:00', 4, 'Inflatable Boat, Food Packets, 4 Life Jackets', 'Successful', 'Family evacuated across swollen canal to municipal relief camp.'),
('OP0004', 'VIC0009', 'TEAM0008', 'Cyclone', 'Paradeep Port Colony, Jagatsinghpur', '2026-10-14 08:15:00', '2026-10-14 11:00:00', 2, 'Coastal Cutter, 2 Stretchers, First-Aid Kit', 'Transferred to Hospital', 'Severe chest trauma stabilized - transferred to Jagatsinghpur Civil Hospital.'),
('OP0005', 'VIC0010', 'TEAM0012', 'Flood', 'Teesta Lowland Sector, Jalpaiguri', '2026-10-15 14:00:00', '2026-10-15 15:45:00', 1, 'Ration Packets, Water Cans, Minor Dressing Kit', 'Successful', 'Resident provided dry rations and relocated to panchayat building.'),
('OP0006', 'VIC0013', 'TEAM0011', 'Landslide', 'Munnar Gap Road Sector 3', '2026-10-21 16:15:00', '2026-10-21 18:50:00', 2, 'Winch Ropes, Stretcher, Thermal Blankets', 'Successful', 'Elderly residents brought down hill path - hypothermia treated with thermal covers.'),
('OP0007', 'VIC0015', 'TEAM0015', 'Cyclone', 'Nagapattinam Coast Block C', '2026-10-24 18:00:00', '2026-10-24 19:30:00', 3, 'Emergency Van, Foot Wound Dressings', 'Successful', 'Family evacuated to cyclone relief shelter - puncture wound disinfected.'),
('OP0008', 'VIC0017', 'TEAM0004', 'Flood', 'Cuttack Mahanadi Embankment', '2026-10-27 12:45:00', '2026-10-27 14:15:00', 3, 'Dewatering Hose, Food Packets, Drinking Water', 'Successful', 'Canal seepage cleared and residents given fresh water supply.'),
('OP0009', 'VIC0021', 'TEAM0013', 'Landslide', 'Uttarkashi Gangotri Highway', '2026-11-02 13:40:00', '2026-11-02 16:30:00', 4, 'Hydraulic Jaws, 4x4 Ambulance, Spinal Boards', 'Transferred to Hospital', 'Occupants extricated from crushed car - transferred to Uttarkashi Base Hospital.'),
('OP0010', 'VIC0023', 'TEAM0001', 'Flood', 'Chalakudy Riverbank Zone B', '2026-11-04 11:50:00', '2026-11-04 13:20:00', 2, 'Rescue Boat, Search Torches, High-Energy Biscuits', 'Successful', 'Stranded mother and child evacuated before evening water rise.'),
('OP0011', 'VIC0028', 'TEAM0009', 'Landslide', 'Rudraprayag Alaknanda Bank', '2026-11-09 12:45:00', '2026-11-09 15:30:00', 3, 'Climbing Harness, Splints, Dressing Pack', 'Successful', 'Clavicle fracture immobilized - party guided along high ridge to road head.'),
('OP0012', 'VIC0029', 'TEAM0002', 'Flood', 'Karwar Kali River Delta', '2026-11-10 16:50:00', '2026-11-10 18:30:00', 4, 'Flat-bottom Boat, Water Chlorine Tablets, First-Aid', 'Successful', 'Four villagers brought out of marooned cluster to dry elevation.'),
('OP0013', 'VIC0003', 'TEAM0003', 'Landslide', 'Meppadi Hill Slope, Wayanad', '2026-10-03 12:00:00', '2026-10-03 16:00:00', 3, 'Chainsaws, Shovels, Vacuum Splints, Ambulance', 'Transferred to Hospital', 'Victim extricated from collapsed timber framework and rushed to WIMS Meppadi.'),
('OP0014', 'VIC0011', 'TEAM0005', 'Earthquake', 'Anjar Market Square, Kutch', '2026-10-17 21:15:00', '2026-10-18 01:30:00', 5, 'Concrete Breakers, Search Cameras, Saline IV', 'Critical Care', 'Five survivors retrieved from basement air pocket - transferred to ICU.'),
('OP0015', 'VIC0027', 'TEAM0004', 'Cyclone', 'Gopalpur Seaside Colony', '2026-11-08 16:00:00', '2026-11-08 18:00:00', 1, 'Wheelchair Stretcher, Oxygen Cylinder, Van', 'Transferred to Hospital', 'Elderly cardiac patient evacuated ahead of severe cyclone landfall.'),
('OP0016', 'VIC0002', 'TEAM0002', 'Flood', 'Riverbank Sector 4, Aluva', '2026-10-02 09:15:00', '2026-10-02 12:45:00', 4, 'High-power Inflatable Boat, Thermal Wraps', 'Critical Care', 'Hypothermic elderly stroke victim successfully winched and hospitalized.'),
('OP0017', 'VIC0007', 'TEAM0006', 'Landslide', 'Chamoli Upper Valley, Joshimath', '2026-10-10 11:00:00', '2026-10-10 15:30:00', 6, 'Rock Cutters, Oxygen Concentrator, Ropes', 'Successful', 'Debris cleared from basement airway - all 6 villagers evacuated safely.'),
('OP0018', 'VIC0016', 'TEAM0014', 'Earthquake', 'Killari Earthquake Memorial Zone', '2026-10-26 09:00:00', '2026-10-26 13:00:00', 1, 'Hydraulic Jack, Spinal Immobilizer, Paramedics', 'Critical Care', 'Pinned survivor released without crush syndrome complications - admitted to trauma ward.'),
('OP0019', 'VIC0018', 'TEAM0009', 'Landslide', 'North Sikkim Valley Road', '2026-10-28 17:30:00', '2026-10-28 20:00:00', 2, 'Vehicle Tow Winch, Thermal Sleeping Bags, Hot Soups', 'Successful', 'Tourists extracted from disabled vehicle - frostbite treated at base camp.'),
('OP0020', 'VIC0019', 'TEAM0015', 'Cyclone', 'Machilipatnam Coastal Hamlet', '2026-10-30 11:30:00', '2026-10-30 13:45:00', 4, 'Amphibious Truck, Infant Kit, 4 Life Jackets', 'Successful', 'Family and toddler safely transported through 3ft seawater surge to school shelter.'),
('OP0021', 'VIC0024', 'TEAM0003', 'Landslide', 'Shimla Ridge Road Sector 9', '2026-11-05 10:15:00', '2026-11-05 13:10:00', 2, 'Spinal Board, Stretcher, Neck Brace, Ambulance', 'Critical Care', 'Elderly victim carefully immobilized with neck collar - transferred to IGMC Shimla.'),
('OP0022', 'VIC0025', 'TEAM0011', 'Flood', 'Mahad Flood Zone, Raigad', '2026-11-06 19:00:00', '2026-11-06 21:30:00', 4, 'Two Heavy Inflatable Dinghies, First-Aid, ORS', 'Successful', 'Chawl residents evacuated from water-locked mezzanine to Mahad Tehsil Camp.')
ON DUPLICATE KEY UPDATE
`victim_code`=VALUES(`victim_code`), `team_code`=VALUES(`team_code`), `disaster_type`=VALUES(`disaster_type`),
`location`=VALUES(`location`), `start_time`=VALUES(`start_time`), `completion_time`=VALUES(`completion_time`),
`people_rescued`=VALUES(`people_rescued`), `resources_used`=VALUES(`resources_used`), `outcome`=VALUES(`outcome`),
`notes`=VALUES(`notes`);
