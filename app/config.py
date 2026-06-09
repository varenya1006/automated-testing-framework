import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    SECRET_KEY = os.getenv("SECRET_KEY", "dev-secret-key")
    MONGO_URI = os.getenv("MONGO_URI", "mongodb://localhost:27017/testing_framework")
    MONGO_DB_NAME = os.getenv("MONGO_DB_NAME", "testing_framework")
    MODEL_NAME = os.getenv("MODEL_NAME", "all-MiniLM-L6-v2")
    SIMILARITY_THRESHOLD = float(os.getenv("SIMILARITY_THRESHOLD", "0.75"))
    LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")
    REPORT_DIR = os.getenv("REPORT_DIR", "./reports")
    LOG_DIR = os.getenv("LOG_DIR", "./logs")
    MAX_CONTENT_LENGTH = int(os.getenv("MAX_CONTENT_LENGTH", "16777216"))

    @staticmethod
    def init_app(app):
        os.makedirs(Config.REPORT_DIR, exist_ok=True)
        os.makedirs(Config.LOG_DIR, exist_ok=True)
