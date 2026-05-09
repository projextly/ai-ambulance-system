-- AI Ambulance System Database Schema

CREATE DATABASE IF NOT EXISTS ambulance_system;
USE ambulance_system;

-- Drop tables if they exist to avoid schema conflicts
DROP TABLE IF EXISTS patient_requests;
DROP TABLE IF EXISTS requests; -- clean up old table
DROP TABLE IF EXISTS drivers;

-- Table for storing driver details and their live location
CREATE TABLE drivers (
    driver_id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    password VARCHAR(255) NOT NULL,
    mobile_number VARCHAR(15) NOT NULL,
    email_id VARCHAR(100) NOT NULL UNIQUE,
    vehicle_number VARCHAR(20) NOT NULL,
    location VARCHAR(150) NOT NULL,
    latitude DECIMAL(10, 8),
    longitude DECIMAL(11, 8),
    status ENUM('available', 'busy', 'offline') DEFAULT 'offline',
    otp VARCHAR(6),
    otp_expiry TIMESTAMP NULL,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
) AUTO_INCREMENT = 101;

-- Table for storing patient requests and assignment status
CREATE TABLE patient_requests (
    id INT AUTO_INCREMENT PRIMARY KEY,
    latitude DECIMAL(10, 8) NOT NULL,
    longitude DECIMAL(11, 8) NOT NULL,
    driver_id INT,
    status ENUM('waiting', 'assigned', 'accepted', 'completed') DEFAULT 'waiting',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (driver_id) REFERENCES drivers(driver_id)
);




