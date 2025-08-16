# /comunidade_nsg/config.py
import os
from dotenv import load_dotenv

load_dotenv()
basedir = os.path.abspath(os.path.dirname(__file__))

class Config:
    """Configurações base da aplicação."""
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'uma-chave-secreta-muito-dificil'
    SQLALCHEMY_DATABASE_URI = os.environ.get('DATABASE_URL') or \
        'sqlite:///' + os.path.join(basedir, 'instance', 'site.db')
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    SOCIAL_FACEBOOK = 'https://www.facebook.com/paroquiansdgracas/'
    SOCIAL_INSTAGRAM = 'https://www.instagram.com/paroquiansgp/'
    SOCIAL_YOUTUBE = 'https://www.youtube.com/paroquiansdgracas'
    # Configurações para upload de arquivos
    UPLOAD_FOLDER = os.path.join(basedir, 'app/static/uploads')
    MAX_CONTENT_LENGTH = 16 * 1024 * 1024  # Limite de 16MB para uploads
    
    