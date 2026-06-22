-- Run this in MySQL to create the database
CREATE DATABASE IF NOT EXISTS fintrack CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE fintrack;

-- Tables are auto-created by SQLAlchemy on startup
-- Just make sure the database exists before starting the backend

-- Optional: Create a dedicated user
-- CREATE USER 'fintrack_user'@'localhost' IDENTIFIED BY 'your_password';
-- GRANT ALL PRIVILEGES ON fintrack.* TO 'fintrack_user'@'localhost';
-- FLUSH PRIVILEGES;
