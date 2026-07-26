"""
AI Shade Finder - Personalized Makeup Recommendation System
Flask Backend Application
"""

from flask import Flask, render_template, request, jsonify, session, redirect, url_for
import json
import mysql.connector
from mysql.connector import pooling
from contextlib import contextmanager
import os
from datetime import datetime

app = Flask(__name__)
app.secret_key = os.environ.get('SECRET_KEY', 'ai-shade-finder-secret-key-2024')

# Database configuration
DB_CONFIG = {
    'host': os.environ.get('DB_HOST', 'localhost'),
    'user': os.environ.get('DB_USER', 'root'),
    'password': os.environ.get('DB_PASSWORD', ''),
    'database': os.environ.get('DB_NAME', 'ai_shade_finder'),
    'charset': 'utf8mb4',
    'collation': 'utf8mb4_unicode_ci'
}

# Connection pool
try:
    db_pool = pooling.MySQLConnectionPool(
        pool_name="shade_pool",
        pool_size=5,
        **DB_CONFIG
    )
except Exception as e:
    print(f"Database pool creation failed: {e}")
    db_pool = None

@contextmanager
def get_db_connection():
    """Get database connection from pool"""
    conn = None
    try:
        if db_pool:
            conn = db_pool.get_connection()
        else:
            conn = mysql.connector.connect(**DB_CONFIG)
        yield conn
    finally:
        if conn:
            conn.close()

def init_db():
    """Initialize database tables"""
    try:
        with get_db_connection() as conn:
            cursor = conn.cursor()
            schema_file = os.path.join(os.path.dirname(__file__), 'database', 'schema.sql')
            with open(schema_file, 'r') as f:
                sql_statements = f.read().split(';')
                for statement in sql_statements:
                    if statement.strip():
                        cursor.execute(statement)
            conn.commit()
            print("Database initialized successfully")
    except Exception as e:
        print(f"Database initialization error: {e}")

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
        ('Light', 'Warm'): {'brightening': 'Light', 'matching': 'Sand Sable'},
        ('Light', 'Cool'): {'brightening': 'Brightener', 'matching': 'Light'},
        ('Light', 'Neutral'): {'brightening': 'Ivory', 'matching': 'Light'},
        ('Medium', 'Warm'): {'brightening': 'Sand Sable', 'matching': 'Medium'},
        ('Medium', 'Cool'): {'brightening': 'Light', 'matching': 'Medium'},
        ('Medium', 'Neutral'): {'brightening': 'Medium', 'matching': 'Medium'},
        ('Tan', 'Warm'): {'brightening': 'Honey', 'matching': 'Tan'},
        ('Tan', 'Cool'): {'brightening': 'Medium', 'matching': 'Tan'},
        ('Tan', 'Neutral'): {'brightening': 'Honey', 'matching': 'Tan'},
        ('Deep', 'Warm'): {'brightening': 'Toffee', 'matching': 'Tan'},
        ('Deep', 'Cool'): {'brightening': 'Medium', 'matching': 'Tan'},
        ('Deep', 'Neutral'): {'brightening': 'Toffee', 'matching': 'Tan'},
    }
    
    BLUSH_MAP = {
        ('Fair', 'Warm'): [{'name': 'Peach', 'reason': 'Peach adds warmth to fair skin with warm undertones'}],
        ('Fair', 'Cool'): [{'name': 'Rose Pink', 'reason': 'Rose pink complements cool undertones beautifully'}],
        ('Fair', 'Neutral'): [{'name': 'Soft Pink', 'reason': 'Soft pink provides a natural flush'}],
        ('Light', 'Warm'): [{'name': 'Coral', 'reason': 'Coral enhances the warm glow of your skin'}],
        ('Light', 'Cool'): [{'name': 'Rose Pink', 'reason': 'Rose pink adds a romantic touch to cool undertones'}],
        ('Light', 'Neutral'): [{'name': 'Peach', 'reason': 'Peach gives a healthy, natural look'}],
        ('Medium', 'Warm'): [{'name': 'Terracotta', 'reason': 'Terracotta complements warm medium skin perfectly'}],
        ('Medium', 'Cool'): [{'name': 'Berry', 'reason': 'Berry tones add depth to cool medium skin'}],
        ('Medium', 'Neutral'): [{'name': 'Mauve', 'reason': 'Mauve provides a sophisticated neutral flush'}],
        ('Tan', 'Warm'): [{'name': 'Terracotta', 'reason': 'Terracotta enhances the natural warmth of tan skin'}],
        ('Tan', 'Cool'): [{'name': 'Berry', 'reason': 'Berry adds beautiful contrast to tan cool skin'}],
        ('Tan', 'Neutral'): [{'name': 'Coral', 'reason': 'Coral brings a vibrant yet natural glow'}],
        ('Deep', 'Warm'): [{'name': 'Terracotta', 'reason': 'Terracotta adds warmth and dimension to deep skin'}],
        ('Deep', 'Cool'): [{'name': 'Berry', 'reason': 'Berry creates a stunning contrast on deep cool skin'}],
        ('Deep', 'Neutral'): [{'name': 'Deep Rose', 'reason': 'Deep rose provides a rich, elegant flush'}],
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
    }
    
    PRIMER_MAP = {
        'Oily': {'name': 'Mattifying Primer', 'brand': 'Maybelline', 'reason': 'Controls oil and minimizes pores'},
        'Dry': {'name': 'Hydrating Primer', 'brand': 'L\'Oréal Paris', 'reason': 'Adds moisture and creates smooth base'},
        'Combination': {'name': 'Blur Perfect Primer', 'brand': 'Lakme', 'reason': 'Balances oily and dry areas'},
        'Sensitive': {'name': 'Silk Blend Primer', 'brand': 'Colorbar', 'reason': 'Gentle formula for sensitive skin'},
        'Normal': {'name': 'Illuminating Primer', 'brand': 'Kay Beauty', 'reason': 'Enhances natural glow'},
    }
    
    @staticmethod
    def get_foundation_recommendation(skin_tone, undertone, finish_preference='Satin'):
        key = (skin_tone, undertone)
        foundation = MakeupRecommender.FOUNDATION_MAP.get(key, MakeupRecommender.FOUNDATION_MAP[('Medium', 'Warm')])
        
        finish_options = {
            'Matte': 'Natural Matte',
            'Dewy': 'Radiant Dewy',
            'Satin': 'Soft Satin'
        }
        
        return {
            'name': foundation['shade'],
            'code': foundation['code'],
            'brand': foundation['brand'],
            'finish': finish_options.get(finish_preference, 'Soft Satin'),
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
            'foundation': MakeupRecommender.get_foundation_recommendation(skin_tone, undertone, finish),
            'concealer': MakeupRecommender.get_concealer_recommendation(skin_tone, undertone),
            'blush': MakeupRecommender.get_blush_recommendation(skin_tone, undertone),
            'lipstick': MakeupRecommender.get_lipstick_recommendation(skin_tone, undertone),
            'extras': MakeupRecommender.get_extras_recommendation(skin_type)
        }

# ==================== ROUTES ====================

@app.route('/')
def landing():
    """Landing page"""
    return render_template('landing.html')

@app.route('/form')
def user_form():
    """User preference form"""
    return render_template('form.html')

@app.route('/recommend', methods=['POST'])
def recommend():
    """Process form and get recommendations"""
    try:
        data = request.get_json() if request.is_json else request.form
        
        name = data.get('name', 'User')
        age = data.get('age', 25)
        skin_tone = data.get('skin_tone', 'Medium')
        undertone = data.get('undertone', 'Warm')
        skin_type = data.get('skin_type', 'Normal')
        finish = data.get('finish', 'Satin')
        coverage = data.get('coverage', 'Medium')
        
        # Get recommendations
        recommendations = MakeupRecommender.get_full_recommendation(
            skin_tone, undertone, skin_type, finish, coverage
        )
        
        # Store in database
        try:
            with get_db_connection() as conn:
                cursor = conn.cursor()
                
                # Insert user
                cursor.execute("""
                    INSERT INTO users (name, age, skin_tone, undertone, skin_type, finish, coverage)
                    VALUES (%s, %s, %s, %s, %s, %s, %s)
                """, (name, age, skin_tone, undertone, skin_type, finish, coverage))
                user_id = cursor.lastrowid
                
                # Insert recommendation
                cursor.execute("""
                    INSERT INTO recommendations (user_id, skin_tone, undertone, skin_type, foundation, concealer, blush, lipstick, extras)
                    VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
                """, (user_id, skin_tone, undertone, skin_type, 
                      json.dumps(recommendations['foundation']),
                      json.dumps(recommendations['concealer']),
                      json.dumps(recommendations['blush']),
                      json.dumps(recommendations['lipstick']),
                      json.dumps(recommendations['extras'])))
                
                conn.commit()
                session['user_id'] = user_id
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
    """Display recommendations"""
    recommendations = session.get('recommendations')
    user_profile = session.get('user_profile')
    
    if not recommendations:
        return redirect(url_for('user_form'))
    
    return render_template('results.html', 
                         recommendations=recommendations, 
                         user=user_profile)

@app.route('/dashboard')
def dashboard():
    """User dashboard"""
    user_id = session.get('user_id')
    user_profile = session.get('user_profile', {})
    recommendations = session.get('recommendations', {})
    
    # Fetch history from database
    history = []
    try:
        with get_db_connection() as conn:
            cursor = conn.cursor(dictionary=True)
            if user_id:
                cursor.execute("""
                    SELECT * FROM recommendations 
                    WHERE user_id = %s 
                    ORDER BY created_at DESC 
                    LIMIT 10
                """, (user_id,))
                history = cursor.fetchall()
    except Exception as e:
        print(f"Database error: {e}")
    
    return render_template('dashboard.html', 
                         user=user_profile,
                         recommendations=recommendations,
                         history=history)

@app.route('/search')
def search():
    """Search products"""
    return render_template('search.html')

@app.route('/api/search', methods=['GET'])
def api_search():
    """API endpoint for product search"""
    query = request.args.get('q', '')
    category = request.args.get('category', '')
    brand = request.args.get('brand', '')
    min_price = request.args.get('min_price', 0)
    max_price = request.args.get('max_price', 1000)
    cruelty_free = request.args.get('cruelty_free', False)
    vegan = request.args.get('vegan', False)
    
    try:
        with get_db_connection() as conn:
            cursor = conn.cursor(dictionary=True)
            
            sql = "SELECT * FROM products WHERE 1=1"
            params = []
            
            if query:
                sql += " AND (name LIKE %s OR shade_name LIKE %s OR brand LIKE %s)"
                params.extend([f'%{query}%', f'%{query}%', f'%{query}%'])
            
            if category:
                sql += " AND category = %s"
                params.append(category)
            
            if brand:
                sql += " AND brand = %s"
                params.append(brand)
            
            sql += " AND price BETWEEN %s AND %s"
            params.extend([min_price, max_price])
            
            if cruelty_free:
                sql += " AND is_cruelty_free = TRUE"
            
            if vegan:
                sql += " AND is_vegan = TRUE"
            
            cursor.execute(sql, params)
            products = cursor.fetchall()
            
            # Convert Decimal to float for JSON serialization
            for product in products:
                if 'price' in product:
                    product['price'] = float(product['price'])
                for key in product:
                    if isinstance(product[key], (bytes, bytearray)):
                        product[key] = product[key].decode('utf-8')
            
            return jsonify({'success': True, 'products': products})
            
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/recommend', methods=['POST'])
def api_recommend():
    """API endpoint for recommendations"""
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

@app.route('/api/brands')
def api_brands():
    """Get unique brands"""
    try:
        with get_db_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT DISTINCT brand FROM products ORDER BY brand")
            brands = [row[0] for row in cursor.fetchall()]
            return jsonify({'success': True, 'brands': brands})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/categories')
def api_categories():
    """Get unique categories"""
    try:
        with get_db_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT DISTINCT category FROM products ORDER BY category")
            categories = [row[0] for row in cursor.fetchall()]
            return jsonify({'success': True, 'categories': categories})
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

if __name__ == '__main__':
    init_db()
    app.run(debug=True, host='0.0.0.0', port=5000)
