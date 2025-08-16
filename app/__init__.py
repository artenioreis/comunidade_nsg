# /comunidade_nsg/app/__init__.py
import os
from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_migrate import Migrate
from flask_login import LoginManager
from config import Config
from datetime import datetime
import locale  # <--- 1. IMPORTE O MÓDULO LOCALE

# Instanciando as extensões
db = SQLAlchemy()
migrate = Migrate()
login_manager = LoginManager()
login_manager.login_view = 'admin.login'
login_manager.login_message = "Por favor, faça login para acessar esta página."
login_manager.login_message_category = "info"

def create_app(config_class=Config):
    """Fábrica da aplicação Flask."""
    app = Flask(__name__, instance_relative_config=True)
    app.config.from_object(config_class)
    
    # --- 2. DEFININDO A LOCALIDADE PARA PORTUGUÊS DO BRASIL ---
    try:
        # Tenta a localidade padrão para sistemas baseados em Unix (Linux, macOS)
        locale.setlocale(locale.LC_TIME, 'pt_BR.UTF-8')
    except locale.Error:
        try:
            # Tenta a localidade padrão para sistemas Windows
            locale.setlocale(locale.LC_TIME, 'Portuguese_Brazil')
        except locale.Error:
            # Se ambos falharem, avisa no console, mas não quebra a aplicação
            print("Aviso: Localidade 'pt_BR.UTF-8' ou 'Portuguese_Brazil' não encontrada. Os meses serão exibidos em inglês.")
    # -------------------------------------------------------------

    try:
        os.makedirs(app.instance_path)
    except OSError:
        pass

    try:
        os.makedirs(app.config['UPLOAD_FOLDER'])
    except OSError:
        pass

    db.init_app(app)
    migrate.init_app(app, db)
    login_manager.init_app(app)

    @app.context_processor
    def inject_now():
        """Injeta a data/hora atual em todos os templates."""
        return {'now': datetime.utcnow()}

    # Importa e registra os Blueprints (rotas)
    from app.routes.frontend import bp as frontend_bp
    app.register_blueprint(frontend_bp)

    from app.routes.admin import bp as admin_bp
    app.register_blueprint(admin_bp, url_prefix='/admin')

    return app

from app import models