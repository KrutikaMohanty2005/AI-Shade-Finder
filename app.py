"""
AI Shade Finder - Personalized Makeup Recommendation System
Flask Backend Application (SQLite)
"""

from flask import Flask, render_template, request, jsonify, session, redirect, url_for
import json
import sqlite3
import os
from datetime import datetime
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__)
app.secret_key = os.environ.get('SECRET_KEY', 'ai-shade-finder-secret-key-2024')

DB_PATH = os.path.join(os.path.dirname(__file__), 'database', 'shade_finder.db')

def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA journal_mode=WAL")
    conn.execute("PRAGMA foreign_keys=ON")
    return conn

def init_db():
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
    conn = get_db()
    cursor = conn.cursor()

    cursor.executescript("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            age INTEGER,
            skin_tone TEXT NOT NULL CHECK(skin_tone IN ('Fair','Light','Medium','Tan','Deep')),
            undertone TEXT NOT NULL CHECK(undertone IN ('Warm','Cool','Neutral','Olive')),
            skin_type TEXT NOT NULL CHECK(skin_type IN ('Oily','Dry','Combination','Sensitive','Normal')),
            finish TEXT DEFAULT 'Satin' CHECK(finish IN ('Matte','Dewy','Satin')),
            coverage TEXT DEFAULT 'Medium' CHECK(coverage IN ('Light','Medium','Full')),
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );

        CREATE TABLE IF NOT EXISTS recommendations (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            skin_tone TEXT NOT NULL,
            undertone TEXT NOT NULL,
            skin_type TEXT NOT NULL,
            foundation TEXT,
            concealer TEXT,
            blush TEXT,
            lipstick TEXT,
            extras TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
        );

        CREATE TABLE IF NOT EXISTS products (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            brand TEXT NOT NULL,
            category TEXT NOT NULL CHECK(category IN ('Foundation','Concealer','Blush','Lipstick','Primer','Setting Spray','Moisturizer','Sunscreen')),
            shade_name TEXT,
            shade_code TEXT,
            price REAL,
            finish TEXT CHECK(finish IN ('Matte','Dewy','Satin','Natural')),
            coverage TEXT CHECK(coverage IN ('Light','Medium','Full')),
            suitable_skin_tones TEXT,
            suitable_undertones TEXT,
            suitable_skin_types TEXT,
            is_cruelty_free INTEGER DEFAULT 0,
            is_vegan INTEGER DEFAULT 0,
            description TEXT,
            image_url TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );

        CREATE TABLE IF NOT EXISTS favorites (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            product_id INTEGER,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
            FOREIGN KEY (product_id) REFERENCES products(id) ON DELETE CASCADE,
            UNIQUE(user_id, product_id)
        );

        CREATE INDEX IF NOT EXISTS idx_products_brand ON products(brand);
        CREATE INDEX IF NOT EXISTS idx_products_category ON products(category);
        CREATE INDEX IF NOT EXISTS idx_products_price ON products(price);
        CREATE INDEX IF NOT EXISTS idx_recommendations_user ON recommendations(user_id);
    """)

    if cursor.execute("SELECT COUNT(*) FROM products").fetchone()[0] == 0:
        sample_products = [
            ('Fit Me Matte + Poreless Foundation', 'Maybelline', 'Foundation', 'Warm Beige', '220', 899.00, 'Matte', 'Medium', '["Medium","Tan"]', '["Warm","Neutral"]', '["Oily","Combination"]', 1, 0, 'Natural coverage with a matte finish'),
            ('Fit Me Matte + Poreless Foundation', 'Maybelline', 'Foundation', 'Classic Ivory', '120', 899.00, 'Matte', 'Medium', '["Fair","Light"]', '["Cool","Neutral"]', '["Oily","Combination"]', 1, 0, 'Natural coverage with a matte finish'),
            ('Fit Me Dewy + Smooth Foundation', 'Maybelline', 'Foundation', 'Sun Beige', '310', 899.00, 'Dewy', 'Medium', '["Medium","Tan"]', '["Warm","Olive"]', '["Dry","Normal"]', 1, 0, 'Hydrating formula with radiant finish'),
            ('Lumi Magique Foundation', "L'Oréal Paris", 'Foundation', 'Rose Beige', 'D2', 1499.00, 'Natural', 'Full', '["Light","Medium"]', '["Cool","Neutral"]', '["Normal","Combination"]', 1, 0, '24-hour wear with luminous finish'),
            ('True Match Foundation', "L'Oréal Paris", 'Foundation', 'Sand Beige', 'D3', 1299.00, 'Natural', 'Medium', '["Medium","Tan"]', '["Warm","Neutral"]', '["Normal","Combination"]', 1, 0, 'Blendable formula with true-to-skin match'),
            ('Ace of Base Foundation', 'Lakme', 'Foundation', 'Ivory Rose', '01', 999.00, 'Matte', 'Full', '["Fair","Light"]', '["Cool","Neutral"]', '["Oily","Combination"]', 1, 0, 'Full coverage matte foundation'),
            ('9 to 5 Primer + Matte Foundation', 'Lakme', 'Foundation', 'Maple Sugar', '03', 1199.00, 'Matte', 'Medium', '["Medium","Tan"]', '["Warm","Olive"]', '["Oily","Combination"]', 1, 0, 'Primer-infused long wear foundation'),
            ('Revlon ColorStay Foundation', 'Revlon', 'Foundation', 'Medium Beige', '240', 1399.00, 'Matte', 'Full', '["Medium","Tan"]', '["Warm","Neutral"]', '["Oily","Combination"]', 1, 0, '24-hour wear foundation'),
            ('Colorbar USA Foundation', 'Colorbar', 'Foundation', 'Honey Beige', '003', 1899.00, 'Satin', 'Full', '["Medium","Tan"]', '["Warm","Neutral"]', '["Normal","Dry"]', 1, 1, 'Silk serum foundation'),
            ('Stay Quirky Foundation', 'Swiss Beauty', 'Foundation', 'Nude Beige', '02', 799.00, 'Matte', 'Medium', '["Light","Medium"]', '["Neutral","Cool"]', '["Normal","Combination"]', 1, 0, 'Lightweight matte foundation'),
            ('MARS Foundation', 'MARS Cosmetics', 'Foundation', 'Warm Sand', '03', 1099.00, 'Satin', 'Full', '["Medium","Tan"]', '["Warm","Olive"]', '["Normal","Dry"]', 1, 1, 'High coverage satin foundation'),
            ('Fondotinta Foundation', 'Faces Canada', 'Foundation', 'Natural Beige', '02', 1299.00, 'Natural', 'Medium', '["Light","Medium"]', '["Neutral","Warm"]', '["Normal","Dry"]', 1, 1, 'Skin-loving formula'),
            ('Kay Beauty Foundation', 'Kay Beauty', 'Foundation', 'Toast', '04', 1599.00, 'Satin', 'Full', '["Tan","Deep"]', '["Warm","Neutral"]', '["Normal","Dry"]', 1, 0, 'HD Studio foundation'),
            ('Huda Beauty Foundation', 'Huda Beauty', 'Foundation', 'Toasted Coconut', '430G', 3999.00, 'Matte', 'Full', '["Tan","Deep"]', '["Warm","Neutral"]', '["Normal","Dry"]', 1, 0, 'Faux Filter foundation'),
            ('MAC Studio Fix Foundation', 'MAC Cosmetics', 'Foundation', 'NC42', 'NC42', 3600.00, 'Matte', 'Full', '["Tan","Deep"]', '["Warm","Olive"]', '["Normal","Dry"]', 1, 0, '12-hour wear foundation'),
            ('Prolongwear Foundation', 'MAC Cosmetics', 'Foundation', 'NC30', 'NC30', 3600.00, 'Natural', 'Full', '["Medium"]', '["Warm","Neutral"]', '["Normal","Dry"]', 1, 0, 'Long-wearing comfortable foundation'),
            ('Fit Me Concealer', 'Maybelline', 'Concealer', 'Sand Sable', '25', 799.00, 'Natural', 'Medium', '["Medium","Tan"]', '["Warm","Neutral"]', '["Normal","Dry"]', 1, 0, 'Weightless coverage'),
            ('Fit Me Concealer', 'Maybelline', 'Concealer', 'Fair', '15', 799.00, 'Natural', 'Medium', '["Fair","Light"]', '["Cool","Neutral"]', '["Normal","Dry"]', 1, 0, 'Weightless coverage'),
            ('Instant Age Rewind Concealer', 'Maybelline', 'Concealer', 'Brightener', '160', 999.00, 'Natural', 'Medium', '["Fair","Light","Medium"]', '["Warm","Cool","Neutral","Olive"]', '["Normal","Dry"]', 1, 0, 'Brightening treatment concealer'),
            ('Lumi Magique Concealer', "L'Oréal Paris", 'Concealer', 'Light', '01', 1199.00, 'Natural', 'Full', '["Fair","Light"]', '["Cool","Neutral"]', '["Normal","Dry"]', 1, 0, 'Brightening concealer'),
            ('Ace of Base Concealer', 'Lakme', 'Concealer', 'Ivory', '01', 899.00, 'Matte', 'Full', '["Fair","Light"]', '["Cool","Neutral"]', '["Oily","Combination"]', 1, 0, 'Full coverage concealer'),
            ('Colorbar Concealer', 'Colorbar', 'Concealer', 'Honey', '003', 1499.00, 'Satin', 'Full', '["Medium","Tan"]', '["Warm","Neutral"]', '["Normal","Dry"]', 1, 1, 'Flawless finish concealer'),
            ('MARS Concealer', 'MARS Cosmetics', 'Concealer', 'Medium', '02', 999.00, 'Natural', 'Medium', '["Medium","Tan"]', '["Warm","Neutral"]', '["Normal","Dry"]', 1, 1, 'Crease-proof concealer'),
            ('Kay Beauty Concealer', 'Kay Beauty', 'Concealer', 'Tan', '03', 1299.00, 'Satin', 'Full', '["Tan","Deep"]', '["Warm","Neutral"]', '["Normal","Dry"]', 1, 0, 'HD Studio concealer'),
            ('Huda Beauty Concealer', 'Huda Beauty', 'Concealer', 'Toffee', '04', 2999.00, 'Matte', 'Full', '["Tan","Deep"]', '["Warm","Neutral"]', '["Normal","Dry"]', 1, 0, 'Overachiever concealer'),
            ('MAC Pro Longwear Concealer', 'MAC Cosmetics', 'Concealer', 'NC30', 'NC30', 2800.00, 'Matte', 'Full', '["Medium"]', '["Warm","Neutral"]', '["Normal","Dry"]', 1, 0, '12-hour wear concealer'),
            ('Fit Me Blush', 'Maybelline', 'Blush', 'Peach', '100', 699.00, 'Matte', 'Light', '["Fair","Light","Medium"]', '["Warm","Neutral"]', '["Normal","Dry"]', 1, 0, 'Natural flush of color'),
            ('Fit Me Blush', 'Maybelline', 'Blush', 'Rose', '200', 699.00, 'Matte', 'Light', '["Light","Medium"]', '["Cool","Neutral"]', '["Normal","Dry"]', 1, 0, 'Natural flush of color'),
            ('Lumi Magique Blush', "L'Oréal Paris", 'Blush', 'Coral Glow', '01', 1199.00, 'Dewy', 'Light', '["Medium","Tan"]', '["Warm","Olive"]', '["Normal","Dry"]', 1, 0, 'Luminous cheek color'),
            ('Lakme Blush', 'Lakme', 'Blush', 'Rose Pink', '02', 799.00, 'Matte', 'Light', '["Light","Medium"]', '["Cool","Neutral"]', '["Normal","Dry"]', 1, 0, 'Silky smooth blush'),
            ('Colorbar Blush', 'Colorbar', 'Blush', 'Berry', '005', 1299.00, 'Satin', 'Medium', '["Medium","Tan","Deep"]', '["Cool","Neutral"]', '["Normal","Dry"]', 1, 1, 'Silk blend blush'),
            ('Swiss Beauty Blush', 'Swiss Beauty', 'Blush', 'Peach', '01', 599.00, 'Matte', 'Light', '["Fair","Light","Medium"]', '["Warm","Neutral"]', '["Normal","Dry"]', 1, 0, 'Baked blush formula'),
            ('MARS Blush', 'MARS Cosmetics', 'Blush', 'Coral', '03', 899.00, 'Satin', 'Medium', '["Medium","Tan"]', '["Warm","Olive"]', '["Normal","Dry"]', 1, 1, 'High pigment blush'),
            ('Faces Canada Blush', 'Faces Canada', 'Blush', 'Mauve', '04', 1099.00, 'Satin', 'Medium', '["Light","Medium","Tan"]', '["Cool","Neutral"]', '["Normal","Dry"]', 1, 1, 'Ultra smooth blush'),
            ('Kay Beauty Blush', 'Kay Beauty', 'Blush', 'Terracotta', '05', 1199.00, 'Matte', 'Medium', '["Medium","Tan","Deep"]', '["Warm","Olive"]', '["Normal","Dry"]', 1, 0, 'HD Studio blush'),
            ('Huda Beauty Blush', 'Huda Beauty', 'Blush', 'Peachy', '01', 2499.00, 'Matte', 'Medium', '["Fair","Light","Medium"]', '["Warm","Neutral"]', '["Normal","Dry"]', 1, 0, 'Powder blush'),
            ('MAC Blush', 'MAC Cosmetics', 'Blush', 'Peach', 'Peach', 2400.00, 'Satin', 'Medium', '["Light","Medium"]', '["Warm","Neutral"]', '["Normal","Dry"]', 1, 0, 'Powder blush'),
            ('Color Sensational Lipstick', 'Maybelline', 'Lipstick', 'Nude Peach', '657', 899.00, 'Matte', 'Full', '["Fair","Light","Medium"]', '["Warm","Neutral"]', '["Normal","Dry"]', 1, 0, 'Comfortable matte lipstick'),
            ('Color Sensational Lipstick', 'Maybelline', 'Lipstick', 'Warm Brown', '660', 899.00, 'Matte', 'Full', '["Medium","Tan"]', '["Warm","Neutral"]', '["Normal","Dry"]', 1, 0, 'Comfortable matte lipstick'),
            ('Color Sensational Lipstick', 'Maybelline', 'Lipstick', 'Classic Red', '645', 899.00, 'Matte', 'Full', '["Fair","Light","Medium","Tan","Deep"]', '["Warm","Cool","Neutral","Olive"]', '["Normal","Dry"]', 1, 0, 'Comfortable matte lipstick'),
            ("L'Oréal Paris Lipstick", "L'Oréal Paris", 'Lipstick', 'Rose Nude', '233', 1099.00, 'Satin', 'Full', '["Light","Medium"]', '["Cool","Neutral"]', '["Normal","Dry"]', 1, 0, 'Color Riche lipstick'),
            ("L'Oréal Paris Lipstick", "L'Oréal Paris", 'Lipstick', 'Warm Spice', '248', 1099.00, 'Satin', 'Full', '["Medium","Tan"]', '["Warm","Olive"]', '["Normal","Dry"]', 1, 0, 'Color Riche lipstick'),
            ('Lakme Lipstick', 'Lakme', 'Lipstick', 'Berry Crush', '03', 699.00, 'Matte', 'Full', '["Light","Medium","Tan"]', '["Cool","Neutral"]', '["Normal","Dry"]', 1, 0, '9 to 5 primer matte'),
            ('Lakme Lipstick', 'Lakme', 'Lipstick', 'Coral Blush', '01', 699.00, 'Matte', 'Full', '["Fair","Light","Medium"]', '["Warm","Neutral"]', '["Normal","Dry"]', 1, 0, '9 to 5 primer matte'),
            ('Colorbar Lipstick', 'Colorbar', 'Lipstick', 'Nude Mauve', '001', 1499.00, 'Matte', 'Full', '["Light","Medium"]', '["Cool","Neutral"]', '["Normal","Dry"]', 1, 1, 'Matte lick lipstick'),
            ('Colorbar Lipstick', 'Colorbar', 'Lipstick', 'Hot Scarlet', '008', 1499.00, 'Matte', 'Full', '["Fair","Light","Medium","Tan","Deep"]', '["Warm","Cool","Neutral","Olive"]', '["Normal","Dry"]', 1, 1, 'Matte lick lipstick'),
            ('Swiss Beauty Lipstick', 'Swiss Beauty', 'Lipstick', 'Nude Peach', '01', 499.00, 'Matte', 'Full', '["Fair","Light","Medium"]', '["Warm","Neutral"]', '["Normal","Dry"]', 1, 0, 'Bold matte lipstick'),
            ('MARS Lipstick', 'MARS Cosmetics', 'Lipstick', 'Warm Brown', '05', 799.00, 'Matte', 'Full', '["Medium","Tan"]', '["Warm","Neutral"]', '["Normal","Dry"]', 1, 1, 'Lip Affair matte'),
            ('Faces Canada Lipstick', 'Faces Canada', 'Lipstick', 'Rose Pink', '03', 999.00, 'Satin', 'Full', '["Light","Medium"]', '["Cool","Neutral"]', '["Normal","Dry"]', 1, 1, 'Ultimate pro matte'),
            ('Kay Beauty Lipstick', 'Kay Beauty', 'Lipstick', 'Classic Red', '06', 1299.00, 'Matte', 'Full', '["Fair","Light","Medium","Tan","Deep"]', '["Warm","Cool","Neutral","Olive"]', '["Normal","Dry"]', 1, 0, 'Matteinee matte lipstick'),
            ('Huda Beauty Lipstick', 'Huda Beauty', 'Lipstick', 'Bombshell', '001', 2599.00, 'Matte', 'Full', '["Fair","Light","Medium"]', '["Warm","Neutral"]', '["Normal","Dry"]', 1, 0, 'Power Bullet matte'),
            ('Huda Beauty Lipstick', 'Huda Beauty', 'Lipstick', 'Icon', '003', 2599.00, 'Matte', 'Full', '["Fair","Light","Medium","Tan","Deep"]', '["Warm","Cool","Neutral","Olive"]', '["Normal","Dry"]', 1, 0, 'Power Bullet matte'),
            ('MAC Lipstick', 'MAC Cosmetics', 'Lipstick', 'Velvet Teddy', 'Velvet Teddy', 2000.00, 'Matte', 'Full', '["Light","Medium","Tan"]', '["Warm","Neutral"]', '["Normal","Dry"]', 1, 0, 'Iconic matte lipstick'),
            ('MAC Lipstick', 'MAC Cosmetics', 'Lipstick', 'Ruby Woo', 'Ruby Woo', 2000.00, 'Matte', 'Full', '["Fair","Light","Medium","Tan","Deep"]', '["Cool","Neutral"]', '["Normal","Dry"]', 1, 0, 'Retro matte lipstick'),
            ('MAC Lipstick', 'MAC Cosmetics', 'Lipstick', 'Diva', 'Diva', 2000.00, 'Matte', 'Full', '["Tan","Deep"]', '["Cool","Neutral"]', '["Normal","Dry"]', 1, 0, 'Intense dark red'),
            ('Fit Me Matte + Poreless Primer', 'Maybelline', 'Primer', 'Universal', '01', 999.00, 'Matte', 'Light', '["Fair","Light","Medium","Tan","Deep"]', '["Warm","Cool","Neutral","Olive"]', '["Oily","Combination"]', 1, 0, 'Mattifying primer'),
            ('Lumi Magique Primer', "L'Oréal Paris", 'Primer', 'Glow', '01', 1299.00, 'Dewy', 'Light', '["Fair","Light","Medium","Tan","Deep"]', '["Warm","Cool","Neutral","Olive"]', '["Dry","Normal"]', 1, 0, 'Illuminating primer'),
            ('Lakme Blur Perfect Primer', 'Lakme', 'Primer', 'Universal', '01', 899.00, 'Matte', 'Light', '["Fair","Light","Medium","Tan","Deep"]', '["Warm","Cool","Neutral","Olive"]', '["Oily","Combination"]', 1, 0, 'Pore minimizing primer'),
            ('Colorbar Primer', 'Colorbar', 'Primer', 'Perfect Match', '001', 1699.00, 'Natural', 'Light', '["Fair","Light","Medium","Tan","Deep"]', '["Warm","Cool","Neutral","Olive"]', '["Oily","Dry","Combination","Sensitive","Normal"]', 1, 1, 'Silk blend primer'),
            ('MARS Primer', 'MARS Cosmetics', 'Primer', 'Mattifying', '01', 899.00, 'Matte', 'Light', '["Fair","Light","Medium","Tan","Deep"]', '["Warm","Cool","Neutral","Olive"]', '["Oily","Combination"]', 1, 1, 'Oil-free primer'),
            ('Faces Canada Primer', 'Faces Canada', 'Primer', 'Hydrating', '02', 1199.00, 'Dewy', 'Light', '["Fair","Light","Medium","Tan","Deep"]', '["Warm","Cool","Neutral","Olive"]', '["Dry","Normal"]', 1, 1, 'Skin care primer'),
            ('Kay Beauty Primer', 'Kay Beauty', 'Primer', 'Glow', '01', 1399.00, 'Dewy', 'Light', '["Fair","Light","Medium","Tan","Deep"]', '["Warm","Cool","Neutral","Olive"]', '["Dry","Normal"]', 1, 0, 'Illuminating primer'),
            ('Fit Me Setting Spray', 'Maybelline', 'Setting Spray', 'Matte', '01', 999.00, 'Matte', 'Light', '["Fair","Light","Medium","Tan","Deep"]', '["Warm","Cool","Neutral","Olive"]', '["Oily","Combination"]', 1, 0, '12-hour wear setting spray'),
            ("L'Oréal Paris Setting Spray", "L'Oréal Paris", 'Setting Spray', 'Infallible', '01', 1299.00, 'Natural', 'Light', '["Fair","Light","Medium","Tan","Deep"]', '["Warm","Cool","Neutral","Olive"]', '["Oily","Dry","Combination","Sensitive","Normal"]', 1, 0, '24-hour setting spray'),
            ('Lakme Setting Spray', 'Lakme', 'Setting Spray', 'Absolute', '01', 799.00, 'Natural', 'Light', '["Fair","Light","Medium","Tan","Deep"]', '["Warm","Cool","Neutral","Olive"]', '["Oily","Dry","Combination","Sensitive","Normal"]', 1, 0, 'Oil-free setting spray'),
            ('Colorbar Setting Spray', 'Colorbar', 'Setting Spray', 'Fixing', '001', 1499.00, 'Natural', 'Light', '["Fair","Light","Medium","Tan","Deep"]', '["Warm","Cool","Neutral","Olive"]', '["Oily","Dry","Combination","Sensitive","Normal"]', 1, 1, 'Makeup fixer spray'),
            ('MAC Setting Spray', 'MAC Cosmetics', 'Setting Spray', 'Fix+', 'Original', 2600.00, 'Dewy', 'Light', '["Fair","Light","Medium","Tan","Deep"]', '["Warm","Cool","Neutral","Olive"]', '["Oily","Dry","Combination","Sensitive","Normal"]', 1, 0, 'Hydrating mist'),
            ('Hydra Extreme Moisturizer', 'Maybelline', 'Moisturizer', 'Normal', '01', 1199.00, 'Natural', 'Light', '["Fair","Light","Medium","Tan","Deep"]', '["Warm","Cool","Neutral","Olive"]', '["Normal","Combination"]', 1, 0, '24-hour hydration'),
            ("L'Oréal Paris Moisturizer", "L'Oréal Paris", 'Moisturizer', 'Revitalift', '01', 1999.00, 'Natural', 'Light', '["Fair","Light","Medium","Tan","Deep"]', '["Warm","Cool","Neutral","Olive"]', '["Oily","Dry","Combination","Sensitive","Normal"]', 1, 0, 'Anti-aging moisturizer'),
            ('Lakme Moisturizer', 'Lakme', 'Moisturizer', 'Peach Milk', '01', 699.00, 'Natural', 'Light', '["Fair","Light","Medium","Tan","Deep"]', '["Warm","Cool","Neutral","Olive"]', '["Oily","Dry","Combination","Sensitive","Normal"]', 1, 0, 'Light moisturizer'),
            ('Colorbar Moisturizer', 'Colorbar', 'Moisturizer', 'Hydrating', '001', 1599.00, 'Natural', 'Light', '["Fair","Light","Medium","Tan","Deep"]', '["Warm","Cool","Neutral","Olive"]', '["Dry","Normal"]', 1, 1, 'Nourishing moisturizer'),
            ('Huda Beauty Moisturizer', 'Huda Beauty', 'Moisturizer', 'Glass', '01', 3299.00, 'Dewy', 'Light', '["Fair","Light","Medium","Tan","Deep"]', '["Warm","Cool","Neutral","Olive"]', '["Oily","Dry","Combination","Sensitive","Normal"]', 1, 0, 'Glass skin moisturizer'),
            ('UV Protect Sunscreen', 'Maybelline', 'Sunscreen', 'SPF 50', '01', 1299.00, 'Natural', 'Light', '["Fair","Light","Medium","Tan","Deep"]', '["Warm","Cool","Neutral","Olive"]', '["Oily","Dry","Combination","Sensitive","Normal"]', 1, 0, 'UV protection'),
            ("L'Oréal Paris Sunscreen", "L'Oréal Paris", 'Sunscreen', 'UV Perfect', '01', 1699.00, 'Natural', 'Light', '["Fair","Light","Medium","Tan","Deep"]', '["Warm","Cool","Neutral","Olive"]', '["Oily","Dry","Combination","Sensitive","Normal"]', 1, 0, 'UV protection'),
            ('Lakme Sunscreen', 'Lakme', 'Sunscreen', 'Sun Expert', '01', 899.00, 'Natural', 'Light', '["Fair","Light","Medium","Tan","Deep"]', '["Warm","Cool","Neutral","Olive"]', '["Oily","Dry","Combination","Sensitive","Normal"]', 1, 0, 'SPF 50 protection'),
            ('Colorbar Sunscreen', 'Colorbar', 'Sunscreen', 'UV Shield', '001', 1899.00, 'Natural', 'Light', '["Fair","Light","Medium","Tan","Deep"]', '["Warm","Cool","Neutral","Olive"]', '["Oily","Dry","Combination","Sensitive","Normal"]', 1, 1, 'Broad spectrum protection'),
            ('Faces Canada Sunscreen', 'Faces Canada', 'Sunscreen', 'SPF 50', '01', 1099.00, 'Natural', 'Light', '["Fair","Light","Medium","Tan","Deep"]', '["Warm","Cool","Neutral","Olive"]', '["Oily","Dry","Combination","Sensitive","Normal"]', 1, 1, 'Lightweight sunscreen'),
        ]
        cursor.executemany(
            "INSERT INTO products (name, brand, category, shade_name, shade_code, price, finish, coverage, suitable_skin_tones, suitable_undertones, suitable_skin_types, is_cruelty_free, is_vegan, description) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
            sample_products
        )

    conn.commit()
    conn.close()
    print("Database initialized successfully")

# ==================== RECOMMENDATION ENGINE ====================

class MakeupRecommender:
    """Rule-based makeup recommendation engine"""

    FOUNDATION_MAP = {
        ('Fair', 'Warm'): {'shade': 'Warm Porcelain', 'code': 'W1', 'brand': 'Maybelline'},
        ('Fair', 'Cool'): {'shade': 'Classic Ivory', 'code': '120', 'brand': 'Maybelline'},
        ('Fair', 'Neutral'): {'shade': 'Ivory Rose', 'code': '01', 'brand': 'Lakme'},
        ('Fair', 'Olive'): {'shade': 'Ivory Beige', 'code': '02', 'brand': 'Lakme'},
        ('Light', 'Warm'): {'shade': 'Sun Beige', 'code': '310', 'brand': 'Maybelline'},
        ('Light', 'Cool'): {'shade': 'Rose Beige', 'code': 'D2', 'brand': "L'Oréal Paris"},
        ('Light', 'Neutral'): {'shade': 'Natural Beige', 'code': '02', 'brand': 'Faces Canada'},
        ('Light', 'Olive'): {'shade': 'Sand Beige', 'code': 'D3', 'brand': "L'Oréal Paris"},
        ('Medium', 'Warm'): {'shade': 'Warm Beige', 'code': '220', 'brand': 'Maybelline'},
        ('Medium', 'Cool'): {'shade': 'Rose Ivory', 'code': 'NC25', 'brand': 'MAC Cosmetics'},
        ('Medium', 'Neutral'): {'shade': 'Nude Beige', 'code': '02', 'brand': 'Swiss Beauty'},
        ('Medium', 'Olive'): {'shade': 'Warm Sand', 'code': '03', 'brand': 'MARS Cosmetics'},
        ('Tan', 'Warm'): {'shade': 'Maple Sugar', 'code': '03', 'brand': 'Lakme'},
        ('Tan', 'Cool'): {'shade': 'Toffee', 'code': '04', 'brand': 'Kay Beauty'},
        ('Tan', 'Neutral'): {'shade': 'Honey Beige', 'code': '003', 'brand': 'Colorbar'},
        ('Tan', 'Olive'): {'shade': 'Warm Tan', 'code': '04', 'brand': 'Kay Beauty'},
        ('Deep', 'Warm'): {'shade': 'Toasted Coconut', 'code': '430G', 'brand': 'Huda Beauty'},
        ('Deep', 'Cool'): {'shade': 'NC50', 'code': 'NC50', 'brand': 'MAC Cosmetics'},
        ('Deep', 'Neutral'): {'shade': 'Cocoa', 'code': '05', 'brand': 'Kay Beauty'},
        ('Deep', 'Olive'): {'shade': 'Deep Sand', 'code': '05', 'brand': 'MARS Cosmetics'},
    }

    CONCEALER_MAP = {
        ('Fair', 'Warm'): {'brightening': 'Light', 'matching': 'Fair'},
        ('Fair', 'Cool'): {'brightening': 'Brightener', 'matching': 'Fair'},
        ('Fair', 'Neutral'): {'brightening': 'Ivory', 'matching': 'Fair'},
        ('Fair', 'Olive'): {'brightening': 'Light', 'matching': 'Fair'},
        ('Light', 'Warm'): {'brightening': 'Light', 'matching': 'Sand Sable'},
        ('Light', 'Cool'): {'brightening': 'Brightener', 'matching': 'Light'},
        ('Light', 'Neutral'): {'brightening': 'Ivory', 'matching': 'Light'},
        ('Light', 'Olive'): {'brightening': 'Light', 'matching': 'Light'},
        ('Medium', 'Warm'): {'brightening': 'Sand Sable', 'matching': 'Medium'},
        ('Medium', 'Cool'): {'brightening': 'Light', 'matching': 'Medium'},
        ('Medium', 'Neutral'): {'brightening': 'Medium', 'matching': 'Medium'},
        ('Medium', 'Olive'): {'brightening': 'Sand Sable', 'matching': 'Medium'},
        ('Tan', 'Warm'): {'brightening': 'Honey', 'matching': 'Tan'},
        ('Tan', 'Cool'): {'brightening': 'Medium', 'matching': 'Tan'},
        ('Tan', 'Neutral'): {'brightening': 'Honey', 'matching': 'Tan'},
        ('Tan', 'Olive'): {'brightening': 'Honey', 'matching': 'Tan'},
        ('Deep', 'Warm'): {'brightening': 'Toffee', 'matching': 'Tan'},
        ('Deep', 'Cool'): {'brightening': 'Medium', 'matching': 'Tan'},
        ('Deep', 'Neutral'): {'brightening': 'Toffee', 'matching': 'Tan'},
        ('Deep', 'Olive'): {'brightening': 'Toffee', 'matching': 'Tan'},
    }

    BLUSH_MAP = {
        ('Fair', 'Warm'): [{'name': 'Peach', 'reason': 'Peach adds warmth to fair skin with warm undertones'}],
        ('Fair', 'Cool'): [{'name': 'Rose Pink', 'reason': 'Rose pink complements cool undertones beautifully'}],
        ('Fair', 'Neutral'): [{'name': 'Soft Pink', 'reason': 'Soft pink provides a natural flush'}],
        ('Fair', 'Olive'): [{'name': 'Peach', 'reason': 'Peach enhances the warm olive undertone naturally'}],
        ('Light', 'Warm'): [{'name': 'Coral', 'reason': 'Coral enhances the warm glow of your skin'}],
        ('Light', 'Cool'): [{'name': 'Rose Pink', 'reason': 'Rose pink adds a romantic touch to cool undertones'}],
        ('Light', 'Neutral'): [{'name': 'Peach', 'reason': 'Peach gives a healthy, natural look'}],
        ('Light', 'Olive'): [{'name': 'Coral', 'reason': 'Coral complements the greenish-golden olive undertone'}],
        ('Medium', 'Warm'): [{'name': 'Terracotta', 'reason': 'Terracotta complements warm medium skin perfectly'}],
        ('Medium', 'Cool'): [{'name': 'Berry', 'reason': 'Berry tones add depth to cool medium skin'}],
        ('Medium', 'Neutral'): [{'name': 'Mauve', 'reason': 'Mauve provides a sophisticated neutral flush'}],
        ('Medium', 'Olive'): [{'name': 'Terracotta', 'reason': 'Terracotta warms up olive medium skin beautifully'}],
        ('Tan', 'Warm'): [{'name': 'Terracotta', 'reason': 'Terracotta enhances the natural warmth of tan skin'}],
        ('Tan', 'Cool'): [{'name': 'Berry', 'reason': 'Berry adds beautiful contrast to tan cool skin'}],
        ('Tan', 'Neutral'): [{'name': 'Coral', 'reason': 'Coral brings a vibrant yet natural glow'}],
        ('Tan', 'Olive'): [{'name': 'Terracotta', 'reason': 'Terracotta deepens the golden olive tones in tan skin'}],
        ('Deep', 'Warm'): [{'name': 'Terracotta', 'reason': 'Terracotta adds warmth and dimension to deep skin'}],
        ('Deep', 'Cool'): [{'name': 'Berry', 'reason': 'Berry creates a stunning contrast on deep cool skin'}],
        ('Deep', 'Neutral'): [{'name': 'Deep Rose', 'reason': 'Deep rose provides a rich, elegant flush'}],
        ('Deep', 'Olive'): [{'name': 'Terracotta', 'reason': 'Terracotta enriches the deep olive complexion'}],
    }

    LIPSTICK_MAP = {
        ('Fair', 'Warm'): {
            'day': {'name': 'Nude Peach', 'code': '657', 'brand': 'Maybelline'},
            'office': {'name': 'Rose Nude', 'code': '233', 'brand': "L'Oréal Paris"},
            'party': {'name': 'Classic Red', 'code': '645', 'brand': 'Maybelline'}
        },
        ('Fair', 'Cool'): {
            'day': {'name': 'Pink Nude', 'code': '01', 'brand': 'Colorbar'},
            'office': {'name': 'Nude Mauve', 'code': '001', 'brand': 'Colorbar'},
            'party': {'name': 'Ruby Woo', 'code': 'Ruby Woo', 'brand': 'MAC Cosmetics'}
        },
        ('Fair', 'Neutral'): {
            'day': {'name': 'Nude Peach', 'code': '01', 'brand': 'Swiss Beauty'},
            'office': {'name': 'Rose Nude', 'code': '233', 'brand': "L'Oréal Paris"},
            'party': {'name': 'Classic Red', 'code': '645', 'brand': 'Maybelline'}
        },
        ('Fair', 'Olive'): {
            'day': {'name': 'Nude Peach', 'code': '657', 'brand': 'Maybelline'},
            'office': {'name': 'Warm Spice', 'code': '248', 'brand': "L'Oréal Paris"},
            'party': {'name': 'Classic Red', 'code': '645', 'brand': 'Maybelline'}
        },
        ('Light', 'Warm'): {
            'day': {'name': 'Nude Peach', 'code': '01', 'brand': 'Swiss Beauty'},
            'office': {'name': 'Warm Spice', 'code': '248', 'brand': "L'Oréal Paris"},
            'party': {'name': 'Classic Red', 'code': '06', 'brand': 'Kay Beauty'}
        },
        ('Light', 'Cool'): {
            'day': {'name': 'Rose Pink', 'code': '03', 'brand': 'Faces Canada'},
            'office': {'name': 'Nude Mauve', 'code': '001', 'brand': 'Colorbar'},
            'party': {'name': 'Bombshell', 'code': '001', 'brand': 'Huda Beauty'}
        },
        ('Light', 'Neutral'): {
            'day': {'name': 'Rose Pink', 'code': '03', 'brand': 'Faces Canada'},
            'office': {'name': 'Rose Nude', 'code': '233', 'brand': "L'Oréal Paris"},
            'party': {'name': 'Classic Red', 'code': '645', 'brand': 'Maybelline'}
        },
        ('Light', 'Olive'): {
            'day': {'name': 'Nude Peach', 'code': '01', 'brand': 'Swiss Beauty'},
            'office': {'name': 'Warm Spice', 'code': '248', 'brand': "L'Oréal Paris"},
            'party': {'name': 'Classic Red', 'code': '06', 'brand': 'Kay Beauty'}
        },
        ('Medium', 'Warm'): {
            'day': {'name': 'Nude Peach', 'code': '657', 'brand': 'Maybelline'},
            'office': {'name': 'Warm Brown', 'code': '660', 'brand': 'Maybelline'},
            'party': {'name': 'Classic Red', 'code': '645', 'brand': 'Maybelline'}
        },
        ('Medium', 'Cool'): {
            'day': {'name': 'Rose Pink', 'code': '03', 'brand': 'Faces Canada'},
            'office': {'name': 'Velvet Teddy', 'code': 'Velvet Teddy', 'brand': 'MAC Cosmetics'},
            'party': {'name': 'Ruby Woo', 'code': 'Ruby Woo', 'brand': 'MAC Cosmetics'}
        },
        ('Medium', 'Neutral'): {
            'day': {'name': 'Rose Pink', 'code': '03', 'brand': 'Faces Canada'},
            'office': {'name': 'Rose Nude', 'code': '233', 'brand': "L'Oréal Paris"},
            'party': {'name': 'Classic Red', 'code': '645', 'brand': 'Maybelline'}
        },
        ('Medium', 'Olive'): {
            'day': {'name': 'Nude Peach', 'code': '657', 'brand': 'Maybelline'},
            'office': {'name': 'Warm Spice', 'code': '248', 'brand': "L'Oréal Paris"},
            'party': {'name': 'Classic Red', 'code': '06', 'brand': 'Kay Beauty'}
        },
        ('Tan', 'Warm'): {
            'day': {'name': 'Warm Brown', 'code': '05', 'brand': 'MARS Cosmetics'},
            'office': {'name': 'Warm Spice', 'code': '248', 'brand': "L'Oréal Paris"},
            'party': {'name': 'Classic Red', 'code': '06', 'brand': 'Kay Beauty'}
        },
        ('Tan', 'Cool'): {
            'day': {'name': 'Rose Pink', 'code': '03', 'brand': 'Faces Canada'},
            'office': {'name': 'Diva', 'code': 'Diva', 'brand': 'MAC Cosmetics'},
            'party': {'name': 'Hot Scarlet', 'code': '008', 'brand': 'Colorbar'}
        },
        ('Tan', 'Neutral'): {
            'day': {'name': 'Warm Brown', 'code': '05', 'brand': 'MARS Cosmetics'},
            'office': {'name': 'Velvet Teddy', 'code': 'Velvet Teddy', 'brand': 'MAC Cosmetics'},
            'party': {'name': 'Hot Scarlet', 'code': '008', 'brand': 'Colorbar'}
        },
        ('Tan', 'Olive'): {
            'day': {'name': 'Warm Brown', 'code': '05', 'brand': 'MARS Cosmetics'},
            'office': {'name': 'Warm Spice', 'code': '248', 'brand': "L'Oréal Paris"},
            'party': {'name': 'Classic Red', 'code': '06', 'brand': 'Kay Beauty'}
        },
        ('Deep', 'Warm'): {
            'day': {'name': 'Warm Brown', 'code': '05', 'brand': 'MARS Cosmetics'},
            'office': {'name': 'Toffee', 'code': '04', 'brand': 'Kay Beauty'},
            'party': {'name': 'Classic Red', 'code': '06', 'brand': 'Kay Beauty'}
        },
        ('Deep', 'Cool'): {
            'day': {'name': 'Berry Crush', 'code': '03', 'brand': 'Lakme'},
            'office': {'name': 'Diva', 'code': 'Diva', 'brand': 'MAC Cosmetics'},
            'party': {'name': 'Ruby Woo', 'code': 'Ruby Woo', 'brand': 'MAC Cosmetics'}
        },
        ('Deep', 'Neutral'): {
            'day': {'name': 'Warm Brown', 'code': '05', 'brand': 'MARS Cosmetics'},
            'office': {'name': 'Diva', 'code': 'Diva', 'brand': 'MAC Cosmetics'},
            'party': {'name': 'Ruby Woo', 'code': 'Ruby Woo', 'brand': 'MAC Cosmetics'}
        },
        ('Deep', 'Olive'): {
            'day': {'name': 'Warm Brown', 'code': '05', 'brand': 'MARS Cosmetics'},
            'office': {'name': 'Toffee', 'code': '04', 'brand': 'Kay Beauty'},
            'party': {'name': 'Classic Red', 'code': '06', 'brand': 'Kay Beauty'}
        },
    }

    PRIMER_MAP = {
        'Oily': {'name': 'Mattifying Primer', 'brand': 'Maybelline', 'reason': 'Controls oil and minimizes pores'},
        'Dry': {'name': 'Hydrating Primer', 'brand': "L'Oréal Paris", 'reason': 'Adds moisture and creates smooth base'},
        'Combination': {'name': 'Blur Perfect Primer', 'brand': 'Lakme', 'reason': 'Balances oily and dry areas'},
        'Sensitive': {'name': 'Silk Blend Primer', 'brand': 'Colorbar', 'reason': 'Gentle formula for sensitive skin'},
        'Normal': {'name': 'Illuminating Primer', 'brand': 'Kay Beauty', 'reason': 'Enhances natural glow'},
    }

    @staticmethod
    def get_foundation_recommendation(skin_tone, undertone, finish_preference='Satin', coverage='Medium'):
        key = (skin_tone, undertone)
        foundation = MakeupRecommender.FOUNDATION_MAP.get(key, MakeupRecommender.FOUNDATION_MAP[('Medium', 'Warm')])

        finish_options = {
            'Matte': 'Natural Matte',
            'Dewy': 'Radiant Dewy',
            'Satin': 'Soft Satin'
        }

        coverage_descriptions = {
            'Light': 'Sheer, natural-looking coverage',
            'Medium': 'Buildable, medium coverage',
            'Full': 'Full, flawless coverage'
        }

        return {
            'name': foundation['shade'],
            'code': foundation['code'],
            'brand': foundation['brand'],
            'finish': finish_options.get(finish_preference, 'Soft Satin'),
            'coverage': coverage_descriptions.get(coverage, 'Buildable, medium coverage'),
            'suitable_for': f'{skin_tone} skin with {undertone} undertone'
        }

    @staticmethod
    def get_concealer_recommendation(skin_tone, undertone):
        key = (skin_tone, undertone)
        concealer = MakeupRecommender.CONCEALER_MAP.get(key, MakeupRecommender.CONCEALER_MAP[('Medium', 'Warm')])

        return {
            'brightening': {
                'shade': concealer['brightening'],
                'purpose': 'Use under eyes for brightening effect'
            },
            'matching': {
                'shade': concealer['matching'],
                'purpose': 'Use to cover blemishes and match skin tone'
            }
        }

    @staticmethod
    def get_blush_recommendation(skin_tone, undertone):
        key = (skin_tone, undertone)
        blushes = MakeupRecommender.BLUSH_MAP.get(key, MakeupRecommender.BLUSH_MAP[('Medium', 'Warm')])
        return blushes[0]

    @staticmethod
    def get_lipstick_recommendation(skin_tone, undertone):
        key = (skin_tone, undertone)
        lipsticks = MakeupRecommender.LIPSTICK_MAP.get(key, MakeupRecommender.LIPSTICK_MAP[('Medium', 'Warm')])
        return lipsticks

    @staticmethod
    def get_extras_recommendation(skin_type):
        primer = MakeupRecommender.PRIMER_MAP.get(skin_type, MakeupRecommender.PRIMER_MAP['Normal'])

        setting_sprays = {
            'Oily': {'name': 'Matte Setting Spray', 'brand': 'Maybelline', 'reason': 'Controls shine throughout the day'},
            'Dry': {'name': 'Hydrating Setting Spray', 'brand': 'MAC Cosmetics', 'reason': 'Adds moisture while setting makeup'},
            'Combination': {'name': 'Natural Finish Setting Spray', 'brand': "L'Oréal Paris", 'reason': 'Balances oil and hydration'},
            'Sensitive': {'name': 'Gentle Setting Spray', 'brand': 'Colorbar', 'reason': 'Soothing formula for sensitive skin'},
            'Normal': {'name': 'Long Wear Setting Spray', 'brand': 'Lakme', 'reason': 'Locks in makeup for all-day wear'},
        }

        moisturizers = {
            'Oily': {'name': 'Oil-Free Moisturizer', 'brand': 'Lakme', 'reason': 'Hydrates without adding shine'},
            'Dry': {'name': 'Intense Hydrating Moisturizer', 'brand': "L'Oréal Paris", 'reason': 'Deep hydration for dry skin'},
            'Combination': {'name': 'Balancing Moisturizer', 'brand': 'Maybelline', 'reason': 'Moisturizes without clogging pores'},
            'Sensitive': {'name': 'Gentle Moisturizer', 'brand': 'Colorbar', 'reason': 'Calming formula for sensitive skin'},
            'Normal': {'name': 'Daily Moisturizer', 'brand': 'Faces Canada', 'reason': 'Lightweight daily hydration'},
        }

        sunscreens = {
            'Oily': {'name': 'Mattifying Sunscreen SPF 50', 'brand': 'Lakme', 'reason': 'Sun protection without greasiness'},
            'Dry': {'name': 'Hydrating Sunscreen SPF 50', 'brand': "L'Oréal Paris", 'reason': 'Moisturizing sun protection'},
            'Combination': {'name': 'Lightweight Sunscreen SPF 50', 'brand': 'Maybelline', 'reason': 'Non-comedogenic sun protection'},
            'Sensitive': {'name': 'Mineral Sunscreen SPF 50', 'brand': 'Colorbar', 'reason': 'Gentle mineral-based protection'},
            'Normal': {'name': 'UV Shield Sunscreen SPF 50', 'brand': 'Faces Canada', 'reason': 'Broad spectrum protection'},
        }

        return {
            'primer': primer,
            'setting_spray': setting_sprays.get(skin_type, setting_sprays['Normal']),
            'moisturizer': moisturizers.get(skin_type, moisturizers['Normal']),
            'sunscreen': sunscreens.get(skin_type, sunscreens['Normal'])
        }

    @staticmethod
    def get_full_recommendation(skin_tone, undertone, skin_type, finish='Satin', coverage='Medium'):
        return {
            'foundation': MakeupRecommender.get_foundation_recommendation(skin_tone, undertone, finish, coverage),
            'concealer': MakeupRecommender.get_concealer_recommendation(skin_tone, undertone),
            'blush': MakeupRecommender.get_blush_recommendation(skin_tone, undertone),
            'lipstick': MakeupRecommender.get_lipstick_recommendation(skin_tone, undertone),
            'extras': MakeupRecommender.get_extras_recommendation(skin_type)
        }

# ==================== ROUTES ====================

@app.route('/')
def landing():
    return render_template('landing.html')

@app.route('/form')
def user_form():
    return render_template('form.html')

@app.route('/recommend', methods=['POST'])
def recommend():
    try:
        data = request.get_json() if request.is_json else request.form

        name = data.get('name', 'User')
        age = data.get('age', 25)
        skin_tone = data.get('skin_tone', 'Medium')
        undertone = data.get('undertone', 'Warm')
        skin_type = data.get('skin_type', 'Normal')
        finish = data.get('finish', 'Satin')
        coverage = data.get('coverage', 'Medium')

        recommendations = MakeupRecommender.get_full_recommendation(
            skin_tone, undertone, skin_type, finish, coverage
        )

        try:
            conn = get_db()
            cursor = conn.cursor()
            cursor.execute(
                "INSERT INTO users (name, age, skin_tone, undertone, skin_type, finish, coverage) VALUES (?,?,?,?,?,?,?)",
                (name, age, skin_tone, undertone, skin_type, finish, coverage)
            )
            user_id = cursor.lastrowid

            cursor.execute(
                "INSERT INTO recommendations (user_id, skin_tone, undertone, skin_type, foundation, concealer, blush, lipstick, extras) VALUES (?,?,?,?,?,?,?,?,?)",
                (user_id, skin_tone, undertone, skin_type,
                 json.dumps(recommendations['foundation']),
                 json.dumps(recommendations['concealer']),
                 json.dumps(recommendations['blush']),
                 json.dumps(recommendations['lipstick']),
                 json.dumps(recommendations['extras']))
            )
            conn.commit()
            session['user_id'] = user_id
            conn.close()
        except Exception as e:
            print(f"Database error: {e}")

        if request.is_json:
            return jsonify({
                'success': True,
                'recommendations': recommendations,
                'user': {
                    'name': name,
                    'skin_tone': skin_tone,
                    'undertone': undertone,
                    'skin_type': skin_type
                }
            })

        session['recommendations'] = recommendations
        session['user_profile'] = {
            'name': name,
            'skin_tone': skin_tone,
            'undertone': undertone,
            'skin_type': skin_type,
            'finish': finish,
            'coverage': coverage
        }
        return redirect(url_for('results'))

    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/results')
def results():
    recommendations = session.get('recommendations')
    user_profile = session.get('user_profile')

    if not recommendations:
        return redirect(url_for('user_form'))

    return render_template('results.html',
                         recommendations=recommendations,
                         user=user_profile)

@app.route('/dashboard')
def dashboard():
    user_id = session.get('user_id')
    user_profile = session.get('user_profile', {})
    recommendations = session.get('recommendations', {})

    history = []
    try:
        conn = get_db()
        cursor = conn.cursor()
        if user_id:
            cursor.execute(
                "SELECT * FROM recommendations WHERE user_id = ? ORDER BY created_at DESC LIMIT 10",
                (user_id,)
            )
            rows = cursor.fetchall()
            for row in rows:
                rec = dict(row)
                rec['foundation'] = json.loads(rec['foundation']) if rec['foundation'] else None
                rec['created_at'] = rec['created_at'][:10] if rec['created_at'] else 'N/A'
                history.append(rec)
        conn.close()
    except Exception as e:
        print(f"Database error: {e}")

    return render_template('dashboard.html',
                         user=user_profile,
                         recommendations=recommendations,
                         history=history)

@app.route('/search')
def search():
    return render_template('search.html')

@app.route('/api/search', methods=['GET'])
def api_search():
    query = request.args.get('q', '')
    category = request.args.get('category', '')
    brand = request.args.get('brand', '')
    min_price = request.args.get('min_price', 0, type=float)
    max_price = request.args.get('max_price', 100000, type=float)
    finish = request.args.get('finish', '')
    coverage = request.args.get('coverage', '')
    cruelty_free = request.args.get('cruelty_free', 'false') == 'true'
    vegan = request.args.get('vegan', 'false') == 'true'

    try:
        conn = get_db()
        cursor = conn.cursor()

        sql = "SELECT * FROM products WHERE 1=1"
        params = []

        if query:
            sql += " AND (name LIKE ? OR shade_name LIKE ? OR brand LIKE ?)"
            params.extend([f'%{query}%', f'%{query}%', f'%{query}%'])

        if category:
            sql += " AND category = ?"
            params.append(category)

        if brand:
            sql += " AND brand = ?"
            params.append(brand)

        if finish:
            sql += " AND finish = ?"
            params.append(finish)

        if coverage:
            sql += " AND coverage = ?"
            params.append(coverage)

        sql += " AND price BETWEEN ? AND ?"
        params.extend([min_price, max_price])

        if cruelty_free:
            sql += " AND is_cruelty_free = 1"

        if vegan:
            sql += " AND is_vegan = 1"

        cursor.execute(sql, params)
        products = [dict(row) for row in cursor.fetchall()]
        conn.close()

        return jsonify({'success': True, 'products': products})

    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/recommend', methods=['POST'])
def api_recommend():
    data = request.get_json()

    skin_tone = data.get('skin_tone', 'Medium')
    undertone = data.get('undertone', 'Warm')
    skin_type = data.get('skin_type', 'Normal')
    finish = data.get('finish', 'Satin')
    coverage = data.get('coverage', 'Medium')

    recommendations = MakeupRecommender.get_full_recommendation(
        skin_tone, undertone, skin_type, finish, coverage
    )

    return jsonify({'success': True, 'recommendations': recommendations})

@app.route('/api/favorites', methods=['GET'])
def get_favorites():
    user_id = session.get('user_id')
    if not user_id:
        return jsonify({'success': False, 'error': 'Not logged in'}), 401
    try:
        conn = get_db()
        cursor = conn.cursor()
        cursor.execute("""
            SELECT f.id as fav_id, p.* FROM favorites f
            JOIN products p ON f.product_id = p.id
            WHERE f.user_id = ?
            ORDER BY f.created_at DESC
        """, (user_id,))
        favorites = [dict(row) for row in cursor.fetchall()]
        conn.close()
        return jsonify({'success': True, 'favorites': favorites})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/favorites', methods=['POST'])
def add_favorite():
    user_id = session.get('user_id')
    if not user_id:
        return jsonify({'success': False, 'error': 'Not logged in'}), 401
    data = request.get_json()
    product_id = data.get('product_id')
    if not product_id:
        return jsonify({'success': False, 'error': 'product_id required'}), 400
    try:
        conn = get_db()
        cursor = conn.cursor()
        cursor.execute(
            "INSERT OR IGNORE INTO favorites (user_id, product_id) VALUES (?, ?)",
            (user_id, product_id)
        )
        conn.commit()
        conn.close()
        return jsonify({'success': True})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/favorites/<int:product_id>', methods=['DELETE'])
def remove_favorite(product_id):
    user_id = session.get('user_id')
    if not user_id:
        return jsonify({'success': False, 'error': 'Not logged in'}), 401
    try:
        conn = get_db()
        cursor = conn.cursor()
        cursor.execute(
            "DELETE FROM favorites WHERE user_id = ? AND product_id = ?",
            (user_id, product_id)
        )
        conn.commit()
        conn.close()
        return jsonify({'success': True})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/brands')
def api_brands():
    try:
        conn = get_db()
        cursor = conn.cursor()
        cursor.execute("SELECT DISTINCT brand FROM products ORDER BY brand")
        brands = [row[0] for row in cursor.fetchall()]
        conn.close()
        return jsonify({'success': True, 'brands': brands})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/categories')
def api_categories():
    try:
        conn = get_db()
        cursor = conn.cursor()
        cursor.execute("SELECT DISTINCT category FROM products ORDER BY category")
        categories = [row[0] for row in cursor.fetchall()]
        conn.close()
        return jsonify({'success': True, 'categories': categories})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

if __name__ == '__main__':
    init_db()
    app.run(debug=True, host='0.0.0.0', port=5000)
