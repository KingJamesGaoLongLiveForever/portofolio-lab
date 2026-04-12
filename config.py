# Read .env files and expose them as a Python class for other app components

import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'dev-secret-key'
    DATABASE_PATH = os.environ.get('DATABASE_PATH') or 'data/portfoliolab.db'
    ALPHAVANTAGE_API_KEY = os.environ.get('ALPHAVANTAGE_API_KEY') or ''
    # Optional append-only security log file (see docs/log_design.md); default stderr only
    SECURITY_LOG_PATH = os.environ.get('SECURITY_LOG_PATH') or ''
    APP_VERSION = os.environ.get('APP_VERSION') or '1.0'