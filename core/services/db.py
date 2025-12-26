import psycopg2
import os

DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "postgresql://postgres:postgres@localhost:5432/secure_ai_os"
)

def get_connection():
    return psycopg2.connect(DATABASE_URL)
