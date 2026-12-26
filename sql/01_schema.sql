CREATE DATABASE IF NOT EXISTS pulsemetrics;

USE pulsemetrics;

CREATE TABLE IF NOT EXISTS users (
    id BIGINT AUTO_INCREMENT PRIMARY KEY,
    external_user_id VARCHAR(128) NOT NULL UNIQUE,
    acquisition_channel VARCHAR(64) NOT NULL DEFAULT 'unknown',
    country VARCHAR(8) NULL,
    created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS events (
    id BIGINT AUTO_INCREMENT PRIMARY KEY,
    event_id VARCHAR(128) NOT NULL UNIQUE,
    user_id BIGINT NOT NULL,
    event_name VARCHAR(100) NOT NULL,
    properties_json JSON NULL,
    occurred_at DATETIME NOT NULL,
    ingested_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT fk_events_user FOREIGN KEY (user_id) REFERENCES users (id),
    INDEX idx_events_user_time (user_id, occurred_at),
    INDEX idx_events_name_time (event_name, occurred_at)
);

CREATE TABLE IF NOT EXISTS experiments (
    id BIGINT AUTO_INCREMENT PRIMARY KEY,
    experiment_key VARCHAR(100) NOT NULL,
    variant VARCHAR(64) NOT NULL,
    user_id BIGINT NOT NULL,
    assigned_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    UNIQUE KEY uq_exp_user (experiment_key, user_id),
    CONSTRAINT fk_exp_user FOREIGN KEY (user_id) REFERENCES users (id)
);