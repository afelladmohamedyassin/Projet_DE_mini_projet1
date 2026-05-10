# config/settings.py

DB_USER = 'postgres'
DB_PASSWORD = '12345678'  
DB_HOST = 'localhost'
DB_PORT = '5432'
DB_NAME = 'mexora_dwh'

# Chaîne de connexion SQLAlchemy
DATABASE_URI = f"postgresql://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}"