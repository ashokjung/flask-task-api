import os

class Config:
    SQLALCHEMY_DATABASE_URI = os.environ.get('DATABASE_URL', 'postgresql+psycopg2://app:app@127.0.0.1:5433/appdb')
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    