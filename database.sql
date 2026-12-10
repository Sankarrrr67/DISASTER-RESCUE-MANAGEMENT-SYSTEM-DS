CREATE DATABASE IF NOT EXISTS drms;
USE drms;

CREATE TABLE IF NOT EXISTS victims (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    age INT NOT NULL,
    location VARCHAR(150) NOT NULL,
    condition_status VARCHAR(100) NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS emergency_requests (
    id INT AUTO_INCREMENT PRIMARY KEY,
    requester_name VARCHAR(100) NOT NULL,
    location VARCHAR(150) NOT NULL,
    emergency_type VARCHAR(100) NOT NULL,
    priority ENUM('Low', 'Medium', 'High', 'Critical') NOT NULL DEFAULT 'Medium',
    description TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS rescue_teams (
    id INT AUTO_INCREMENT PRIMARY KEY,
    team_name VARCHAR(100) NOT NULL,
    leader_name VARCHAR(100) NOT NULL,
    members_count INT NOT NULL,
    specialization VARCHAR(100) NOT NULL,
    status ENUM('Available', 'Deployed', 'Resting') NOT NULL DEFAULT 'Available',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS resources (
    id INT AUTO_INCREMENT PRIMARY KEY,
    resource_name VARCHAR(100) NOT NULL,
    quantity INT NOT NULL,
    unit VARCHAR(50) NOT NULL,
    storage_location VARCHAR(150) NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

INSERT INTO victims (name, age, location, condition_status)
SELECT 'Aarav Sharma', 28, 'Riverbank Sector A', 'Stable'
WHERE NOT EXISTS (SELECT 1 FROM victims WHERE name = 'Aarav Sharma');

INSERT INTO emergency_requests (requester_name, location, emergency_type, priority, description)
SELECT 'Meera Patel', 'Hillview Block 2', 'Medical assistance', 'High', 'Two people need urgent first aid.'
WHERE NOT EXISTS (SELECT 1 FROM emergency_requests WHERE requester_name = 'Meera Patel');

INSERT INTO rescue_teams (team_name, leader_name, members_count, specialization, status)
SELECT 'Rapid Response Alpha', 'Rohan Das', 6, 'Search and rescue', 'Available'
WHERE NOT EXISTS (SELECT 1 FROM rescue_teams WHERE team_name = 'Rapid Response Alpha');

INSERT INTO resources (resource_name, quantity, unit, storage_location)
SELECT 'First-aid kits', 25, 'kits', 'Central Relief Store'
WHERE NOT EXISTS (SELECT 1 FROM resources WHERE resource_name = 'First-aid kits');
