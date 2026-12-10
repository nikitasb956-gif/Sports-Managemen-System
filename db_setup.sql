-- ====================================================================
-- SPORTS CLUB MANAGEMENT SYSTEM - MYSQL DATABASE CREATION SCRIPT
-- MCA Minor Project Database Schema Definition
-- ====================================================================

-- 1. Create Database
CREATE DATABASE IF NOT EXISTS `sports_club_db`
    DEFAULT CHARACTER SET utf8mb4
    DEFAULT COLLATE utf8mb4_unicode_ci;

USE `sports_club_db`;

-- 2. Optional: Create Dedicated Application User
-- CREATE USER IF NOT EXISTS 'sports_admin'@'localhost' IDENTIFIED BY 'Sports@2026';
-- GRANT ALL PRIVILEGES ON `sports_club_db`.* TO 'sports_admin'@'localhost';
-- FLUSH PRIVILEGES;

-- ====================================================================
-- TABLE STRUCTURES (Auto-generated & Managed via Django ORM)
-- ====================================================================

-- A. Table: sports_userprofile
-- Stores extended attributes for User (Role, Phone, Gender, Specialization)
CREATE TABLE IF NOT EXISTS `sports_userprofile` (
    `id` BIGINT AUTO_INCREMENT PRIMARY KEY,
    `role` VARCHAR(10) NOT NULL DEFAULT 'PLAYER',
    `phone` VARCHAR(15) NULL,
    `gender` VARCHAR(1) NOT NULL DEFAULT 'M',
    `date_of_birth` DATE NULL,
    `address` LONGTEXT NULL,
    `blood_group` VARCHAR(5) NULL,
    `emergency_contact` VARCHAR(50) NULL,
    `specialization_or_position` VARCHAR(100) NULL,
    `profile_pic` VARCHAR(100) NULL,
    `created_at` DATETIME(6) NOT NULL,
    `user_id` INT NOT NULL UNIQUE,
    CONSTRAINT `fk_profile_auth_user` FOREIGN KEY (`user_id`) REFERENCES `auth_user` (`id`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- B. Table: sports_sport
-- Stores sports disciplines (Cricket, Football, Basketball, etc.)
CREATE TABLE IF NOT EXISTS `sports_sport` (
    `id` BIGINT AUTO_INCREMENT PRIMARY KEY,
    `name` VARCHAR(100) NOT NULL UNIQUE,
    `category_type` VARCHAR(10) NOT NULL DEFAULT 'OUTDOOR',
    `description` LONGTEXT NOT NULL,
    `max_team_members` INT UNSIGNED NOT NULL DEFAULT 11,
    `rules` LONGTEXT NOT NULL,
    `is_active` TINYINT(1) NOT NULL DEFAULT 1,
    `created_at` DATETIME(6) NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- C. Table: sports_team
-- Stores sports squads linked to a sport and coached by a coach
CREATE TABLE IF NOT EXISTS `sports_team` (
    `id` BIGINT AUTO_INCREMENT PRIMARY KEY,
    `name` VARCHAR(100) NOT NULL UNIQUE,
    `description` LONGTEXT NOT NULL,
    `created_at` DATETIME(6) NOT NULL,
    `coach_id` BIGINT NULL,
    `sport_id` BIGINT NOT NULL,
    CONSTRAINT `fk_team_coach` FOREIGN KEY (`coach_id`) REFERENCES `sports_userprofile` (`id`) ON DELETE SET NULL,
    CONSTRAINT `fk_team_sport` FOREIGN KEY (`sport_id`) REFERENCES `sports_sport` (`id`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- D. Table: sports_teammembership
-- Connects Players to Teams with Jersey Number and Captaincy
CREATE TABLE IF NOT EXISTS `sports_teammembership` (
    `id` BIGINT AUTO_INCREMENT PRIMARY KEY,
    `jersey_number` INT UNSIGNED NULL,
    `position` VARCHAR(50) NULL,
    `is_captain` TINYINT(1) NOT NULL DEFAULT 0,
    `joined_at` DATE NOT NULL,
    `player_id` BIGINT NOT NULL,
    `team_id` BIGINT NOT NULL,
    UNIQUE KEY `unique_team_player` (`team_id`, `player_id`),
    CONSTRAINT `fk_teammember_player` FOREIGN KEY (`player_id`) REFERENCES `sports_userprofile` (`id`) ON DELETE CASCADE,
    CONSTRAINT `fk_teammember_team` FOREIGN KEY (`team_id`) REFERENCES `sports_team` (`id`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- E. Table: sports_trainingschedule
-- Practice sessions scheduled for teams
CREATE TABLE IF NOT EXISTS `sports_trainingschedule` (
    `id` BIGINT AUTO_INCREMENT PRIMARY KEY,
    `title` VARCHAR(150) NOT NULL,
    `date` DATE NOT NULL,
    `start_time` TIME NOT NULL,
    `end_time` TIME NOT NULL,
    `venue_or_ground` VARCHAR(150) NOT NULL,
    `description` LONGTEXT NOT NULL,
    `status` VARCHAR(12) NOT NULL DEFAULT 'SCHEDULED',
    `created_at` DATETIME(6) NOT NULL,
    `created_by_id` INT NULL,
    `team_id` BIGINT NOT NULL,
    CONSTRAINT `fk_trainingschedule_team` FOREIGN KEY (`team_id`) REFERENCES `sports_team` (`id`) ON DELETE CASCADE,
    CONSTRAINT `fk_trainingschedule_user` FOREIGN KEY (`created_by_id`) REFERENCES `auth_user` (`id`) ON DELETE SET NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- F. Table: sports_attendance
-- Attendance records; Unique constraint prevents duplicate attendance per session/player
CREATE TABLE IF NOT EXISTS `sports_attendance` (
    `id` BIGINT AUTO_INCREMENT PRIMARY KEY,
    `status` VARCHAR(10) NOT NULL DEFAULT 'PRESENT',
    `remarks` VARCHAR(255) NULL,
    `marked_at` DATETIME(6) NOT NULL,
    `marked_by_id` INT NULL,
    `player_id` BIGINT NOT NULL,
    `training_schedule_id` BIGINT NOT NULL,
    UNIQUE KEY `unique_schedule_player` (`training_schedule_id`, `player_id`),
    CONSTRAINT `fk_attendance_player` FOREIGN KEY (`player_id`) REFERENCES `sports_userprofile` (`id`) ON DELETE CASCADE,
    CONSTRAINT `fk_attendance_schedule` FOREIGN KEY (`training_schedule_id`) REFERENCES `sports_trainingschedule` (`id`) ON DELETE CASCADE,
    CONSTRAINT `fk_attendance_marker` FOREIGN KEY (`marked_by_id`) REFERENCES `auth_user` (`id`) ON DELETE SET NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- G. Table: sports_sportsevent
-- Tournaments, meets, friendly competitions
CREATE TABLE IF NOT EXISTS `sports_sportsevent` (
    `id` BIGINT AUTO_INCREMENT PRIMARY KEY,
    `title` VARCHAR(150) NOT NULL,
    `event_type` VARCHAR(15) NOT NULL DEFAULT 'TOURNAMENT',
    `start_date` DATE NOT NULL,
    `end_date` DATE NOT NULL,
    `venue` VARCHAR(150) NOT NULL,
    `organized_by` VARCHAR(150) NOT NULL,
    `description` LONGTEXT NOT NULL,
    `status` VARCHAR(12) NOT NULL DEFAULT 'UPCOMING',
    `created_at` DATETIME(6) NOT NULL,
    `sport_id` BIGINT NOT NULL,
    CONSTRAINT `fk_event_sport` FOREIGN KEY (`sport_id`) REFERENCES `sports_sport` (`id`) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- H. Table: sports_performance
-- Athlete evaluations scored across fitness, skill, tactical, and overall
CREATE TABLE IF NOT EXISTS `sports_performance` (
    `id` BIGINT AUTO_INCREMENT PRIMARY KEY,
    `assessment_date` DATE NOT NULL,
    `fitness_score` NUMERIC(4, 1) NOT NULL,
    `skill_score` NUMERIC(4, 1) NOT NULL,
    `tactical_score` NUMERIC(4, 1) NOT NULL,
    `overall_rating` NUMERIC(4, 1) NOT NULL,
    `strengths` LONGTEXT NOT NULL,
    `areas_for_improvement` LONGTEXT NOT NULL,
    `feedback` LONGTEXT NOT NULL,
    `created_at` DATETIME(6) NOT NULL,
    `assessed_by_id` INT NULL,
    `event_id` BIGINT NULL,
    `player_id` BIGINT NOT NULL,
    `training_schedule_id` BIGINT NULL,
    CONSTRAINT `fk_performance_player` FOREIGN KEY (`player_id`) REFERENCES `sports_userprofile` (`id`) ON DELETE CASCADE,
    CONSTRAINT `fk_performance_event` FOREIGN KEY (`event_id`) REFERENCES `sports_sportsevent` (`id`) ON DELETE SET NULL,
    CONSTRAINT `fk_performance_schedule` FOREIGN KEY (`training_schedule_id`) REFERENCES `sports_trainingschedule` (`id`) ON DELETE SET NULL,
    CONSTRAINT `fk_performance_assessor` FOREIGN KEY (`assessed_by_id`) REFERENCES `auth_user` (`id`) ON DELETE SET NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
