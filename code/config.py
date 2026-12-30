import os
from pathlib import Path
from dotenv import load_dotenv

# Project configuration
BASE_DIR = Path(__file__).resolve().parent

load_dotenv(BASE_DIR / ".env")


class Config:

    DB_HOST = os.getenv("DB_HOST", "localhost")
    DB_PORT = int(os.getenv("DB_PORT", "5432"))
    DB_NAME = os.getenv("DB_NAME", "utsa_soccer")
    DB_USER = os.getenv("DB_USER")
    DB_PASSWORD = os.getenv("DB_PASSWORD")

    @classmethod
    def validate(cls):

        if not cls.DB_USER or not cls.DB_PASSWORD:
            raise ValueError(
                "Database credentials are missing."
            )


Config.validate()


if __name__ == "__main__":
    print("Configuration loaded successfully")
    print("Host:", Config.DB_HOST)
    print("Port:", Config.DB_PORT)
    print("Database:", Config.DB_NAME)