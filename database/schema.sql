-- AI Shade Finder Database Schema
-- MySQL Database Creation

CREATE DATABASE IF NOT EXISTS ai_shade_finder;
USE ai_shade_finder;

-- Users table
CREATE TABLE IF NOT EXISTS users (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    age INT,
    skin_tone ENUM('Fair', 'Light', 'Medium', 'Tan', 'Deep') NOT NULL,
    undertone ENUM('Warm', 'Cool', 'Neutral', 'Olive') NOT NULL,
    skin_type ENUM('Oily', 'Dry', 'Combination', 'Sensitive', 'Normal') NOT NULL,
    finish ENUM('Matte', 'Dewy', 'Satin') DEFAULT 'Satin',
    coverage ENUM('Light', 'Medium', 'Full') DEFAULT 'Medium',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Recommendations table
CREATE TABLE IF NOT EXISTS recommendations (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT,
    skin_tone ENUM('Fair', 'Light', 'Medium', 'Tan', 'Deep') NOT NULL,
    undertone ENUM('Warm', 'Cool', 'Neutral', 'Olive') NOT NULL,
    skin_type ENUM('Oily', 'Dry', 'Combination', 'Sensitive', 'Normal') NOT NULL,
    foundation JSON,
    concealer JSON,
    blush JSON,
    lipstick JSON,
    extras JSON,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
);

-- Products table for search functionality
CREATE TABLE IF NOT EXISTS products (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(200) NOT NULL,
    brand VARCHAR(100) NOT NULL,
    category ENUM('Foundation', 'Concealer', 'Blush', 'Lipstick', 'Primer', 'Setting Spray', 'Moisturizer', 'Sunscreen') NOT NULL,
    shade_name VARCHAR(100),
    shade_code VARCHAR(50),
    price DECIMAL(10, 2),
    finish ENUM('Matte', 'Dewy', 'Satin', 'Natural'),
    coverage ENUM('Light', 'Medium', 'Full'),
    suitable_skin_tones JSON,
    suitable_undertones JSON,
    suitable_skin_types JSON,
    is_cruelty_free BOOLEAN DEFAULT FALSE,
    is_vegan BOOLEAN DEFAULT FALSE,
    description TEXT,
    image_url VARCHAR(500),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Favorites table
CREATE TABLE IF NOT EXISTS favorites (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT,
    product_id INT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
    FOREIGN KEY (product_id) REFERENCES products(id) ON DELETE CASCADE
);

-- Create indexes for better performance
CREATE INDEX idx_products_brand ON products(brand);
CREATE INDEX idx_products_category ON products(category);
CREATE INDEX idx_products_price ON products(price);
CREATE INDEX idx_recommendations_user ON recommendations(user_id);
