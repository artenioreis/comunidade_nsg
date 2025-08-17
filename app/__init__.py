# /comunidade_nsg/app/__init__.py
import os
from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_migrate import Migrate
from flask_login import LoginManager
from config import Config
from datetime import datetime
import locale

# A linha "from app.models import Popup" foi REMOVIDA daqui.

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
    
    # Define a localidade para Português do Brasil para formatação de datas
    try:
        locale.setlocale(locale.LC_TIME, 'pt_BR.UTF-8')
    except locale.Error:
        try:
            locale.setlocale(locale.LC_TIME, 'Portuguese_Brazil')
        except locale.Error:
            print("Aviso: Localidade 'pt_BR.UTF-8' ou 'Portuguese_Brazil' não encontrada. Os meses serão exibidos em inglês.")

    # Garante que as pastas necessárias existam
    try:
        os.makedirs(app.instance_path)
    except OSError:
        pass
    try:
        os.makedirs(app.config['UPLOAD_FOLDER'])
    except OSError:
        pass

    # Inicializa as extensões com a app
    db.init_app(app)
    migrate.init_app(app, db)
    login_manager.init_app(app)

    # --- Context Processors ---
    
    @app.context_processor
    def inject_now():
        return {'now': datetime.utcnow()}

    @app.context_processor
    def inject_social_links():
        return dict(
            SOCIAL_FACEBOOK=app.config.get('SOCIAL_FACEBOOK'),
            SOCIAL_INSTAGRAM=app.config.get('SOCIAL_INSTAGRAM'),
            SOCIAL_YOUTUBE=app.config.get('SOCIAL_YOUTUBE')
        )

    @app.context_processor
    def inject_popup():
        # --- CORREÇÃO APLICADA AQUI ---
        # A importação foi movida para dentro da função.
        from app.models import Popup
        
        active_popup = Popup.query.filter_by(ativo=True).first()
        return dict(active_popup=active_popup)

    # --- Blueprints (Rotas) ---
    
    from app.routes.frontend import bp as frontend_bp
    app.register_blueprint(frontend_bp)

    from app.routes.admin import bp as admin_bp
    app.register_blueprint(admin_bp, url_prefix='/admin')

    return app

# Importa os modelos para que o Flask-Migrate os reconheça
from app import models