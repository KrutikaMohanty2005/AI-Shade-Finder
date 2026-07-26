# AI Shade Finder - Personalized Makeup Recommendation System

An AI-powered web application that helps users find their perfect makeup shades based on skin tone, undertone, and skin type. Built with Flask, MySQL, and modern web technologies.

![AI Shade Finder](https://img.shields.io/badge/AI-Shade%20Finder-rosegold?style=for-the-badge)
![Python](https://img.shields.io/badge/Python-3.9+-blue?style=for-the-badge&logo=python)
![Flask](https://img.shields.io/badge/Flask-2.3-green?style=for-the-badge&logo=flask)
![MySQL](https://img.shields.io/badge/MySQL-8.0-orange?style=for-the-badge&logo=mysql)

## Features

### Core Features
- **Beautiful Landing Page** - Premium beauty-themed UI with animations
- **AI Shade Finder** - Personalized makeup recommendations
- **Product Search** - Search and filter products by brand, category, price
- **User Dashboard** - View recommendations and history

### Recommendation Engine
- **Foundation Matching** - Based on skin tone and undertone
- **Concealer Suggestions** - Brightening and color-matching shades
- **Blush Recommendations** - Complementary colors for your skin
- **Lipstick Picks** - Day, Office, and Party looks
- **Extra Products** - Primer, Setting Spray, Moisturizer, Sunscreen

### Supported Brands
- Maybelline
- L'Oréal Paris
- Lakme
- MAC Cosmetics
- Huda Beauty
- Colorbar
- Kay Beauty
- Faces Canada
- MARS Cosmetics
- Swiss Beauty

## Tech Stack

| Component | Technology |
|-----------|------------|
| Frontend | HTML5, CSS3, JavaScript |
| Backend | Python Flask |
| Database | MySQL |
| Fonts | Google Fonts (Playfair Display, Poppins) |
| Icons | Font Awesome 6 |

## Project Structure

```
AI Shade Finder/
├── app.py                 # Flask application
├── requirements.txt       # Python dependencies
├── database/
│   ├── schema.sql        # Database schema
│   └── sample_data.sql   # Sample product data
├── static/
│   ├── css/
│   │   └── style.css     # Main stylesheet
│   ├── js/
│   │   └── main.js       # Main JavaScript
│   └── images/           # Image assets
└── templates/
    ├── landing.html      # Landing page
    ├── form.html         # User input form
    ├── results.html      # Recommendations display
    ├── dashboard.html    # User dashboard
    └── search.html       # Product search
```

## Installation

### Prerequisites

1. **Python 3.9+**
2. **MySQL 8.0+**
3. **pip** (Python package manager)

### Setup Instructions

1. **Clone the repository**
   ```bash
   git clone https://github.com/yourusername/ai-shade-finder.git
   cd ai-shade-finder
   ```

2. **Create virtual environment**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Set up MySQL database**
   ```bash
   # Login to MySQL
   mysql -u root -p
   
   # Run schema
   source database/schema.sql
   
   # Import sample data
   source database/sample_data.sql
   ```

5. **Configure environment variables** (optional)
   ```bash
   # Create .env file
   DB_HOST=localhost
   DB_USER=root
   DB_PASSWORD=your_password
   DB_NAME=ai_shade_finder
   SECRET_KEY=your-secret-key
   ```

6. **Run the application**
   ```bash
   python app.py
   ```

7. **Access the application**
   Open your browser and go to `http://localhost:5000`

## Usage

### Finding Your Perfect Shade

1. Click "Start Shade Finder" on the landing page
2. Enter your name and age
3. Select your skin tone (Fair, Light, Medium, Tan, Deep)
4. Choose your undertone (Warm, Cool, Neutral, Olive)
5. Pick your skin type (Oily, Dry, Combination, Sensitive, Normal)
6. Optionally select finish and coverage preferences
7. Click "Get My Recommendations"
8. View your personalized makeup suggestions!

### Searching Products

1. Navigate to the Search page
2. Use the search bar to find products by name, brand, or shade
3. Apply filters for category, brand, price range, finish, or coverage
4. Toggle between grid and list views

## API Endpoints

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/` | GET | Landing page |
| `/form` | GET | User preference form |
| `/recommend` | POST | Get recommendations |
| `/results` | GET | Display recommendations |
| `/dashboard` | GET | User dashboard |
| `/search` | GET | Product search page |
| `/api/search` | GET | Search products API |
| `/api/recommend` | POST | Recommendations API |
| `/api/brands` | GET | Get all brands |
| `/api/categories` | GET | Get all categories |

## Database Schema

### Users Table
- id, name, age, skin_tone, undertone, skin_type, finish, coverage, created_at

### Recommendations Table
- id, user_id, skin_tone, undertone, skin_type, foundation, concealer, blush, lipstick, extras, created_at

### Products Table
- id, name, brand, category, shade_name, shade_code, price, finish, coverage, suitable_skin_tones, suitable_undertones, suitable_skin_types, is_cruelty_free, is_vegan, description

## Future Features

- [ ] Face image upload for AI skin tone detection
- [ ] Acne and dark circle detection
- [ ] Skin health analysis
- [ ] Personalized skincare routine
- [ ] Product rating system
- [ ] User login/signup
- [ ] Admin panel for managing products
- [ ] Wishlist functionality
- [ ] Dark mode support

## Contributing

Contributions are welcome! Please follow these steps:

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit changes (`git commit -m 'Add amazing feature'`)
4. Push to branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## Acknowledgments

- All the beauty brands for inspiration
- Flask documentation
- MySQL documentation
- Font Awesome for icons
- Google Fonts for typography

## Contact

For questions or feedback, please open an issue on GitHub.

---

Made with love for beauty enthusiasts
