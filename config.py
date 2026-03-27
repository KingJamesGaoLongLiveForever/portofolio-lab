# Read .env files and expose them as a Python class for other app components

import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'dev-secret-key'
    DATABASE_PATH = os.environ.get('DATABASE_PATH') or 'data/portfoliolab.db'
    ALPHAVANTAGE_API_KEY = os.environ.get('ALPHAVANTAGE_API_KEY') or ''