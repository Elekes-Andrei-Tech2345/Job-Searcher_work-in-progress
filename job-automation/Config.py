import os
from dotenv import load_dotenv

load_dotenv()

# API Keys
HUNTER_API_KEY = os.getenv("HUNTER_API_KEY", "your_hunter_key_here")
SENDGRID_API_KEY = os.getenv("SENDGRID_API_KEY", "your_sendgrid_key_here")
SENDGRID_FROM_EMAIL = os.getenv("SENDGRID_FROM_EMAIL", "your_email@gmail.com")

# Database
DB_PATH = "data/jobs.db"

# Scraper settings
PROFESSION_HU_BASE_URL = "https://www.profession.hu/allasok/"
SCRAPE_DELAY = 2  # seconds between requests (be respectful)

# Email settings
EMAILS_PER_BATCH = 10
DELAY_BETWEEN_EMAILS = 300  # 5 minutes in seconds

# Flask
FLASK_ENV = "development"
FLASK_DEBUG = True