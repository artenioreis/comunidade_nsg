# /comunidade_nsg/app/models.py
from datetime import datetime
from werkzeug.security import generate_password_hash, check_password_hash
from flask_login import UserMixin
from app import db, login_manager 

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

class User(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(64), index=True, unique=True)
    password_hash = db.Column(db.String(128))

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

class Noticia(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    titulo = db.Column(db.String(120), nullable=False)
    conteudo = db.Column(db.Text, nullable=False)
    data_publicacao = db.Column(db.DateTime, index=True, default=datetime.utcnow)
    imagem_destaque = db.Column(db.String(120), nullable=True)

class Album(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    titulo = db.Column(db.String(120), nullable=False)
    descricao = db.Column(db.String(200))
    fotos = db.relationship('Foto', backref='album', lazy='dynamic', cascade="all, delete-orphan")

class Foto(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    arquivo = db.Column(db.String(120), nullable=False)
    legenda = db.Column(db.String(200))
    album_id = db.Column(db.Integer, db.ForeignKey('album.id'), nullable=False)

class Video(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    titulo = db.Column(db.String(120), nullable=False)
    descricao = db.Column(db.String(200))
    url_video = db.Column(db.String(200), nullable=False)

class Evento(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    titulo = db.Column(db.String(120), nullable=False)
    descricao = db.Column(db.Text)
    data_evento = db.Column(db.DateTime, nullable=False)

class CarouselSlide(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    imagem_arquivo = db.Column(db.String(120), nullable=False)
    titulo = db.Column(db.String(120), nullable=True)
    legenda = db.Column(db.String(200), nullable=True)

class Partner(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    nome = db.Column(db.String(120), nullable=False)
    logo_arquivo = db.Column(db.String(120), nullable=False)
    link_site = db.Column(db.String(200), nullable=True)

class LiturgiaDiaria(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    data_liturgia = db.Column(db.Date, unique=True, nullable=False)
    cor_liturgica = db.Column(db.String(50))
    titulo_celebracao = db.Column(db.String(200))
    primeira_leitura_ref = db.Column(db.String(100))
    primeira_leitura_texto = db.Column(db.Text)
    audio_leitura1 = db.Column(db.String(120), nullable=True)
    salmo_ref = db.Column(db.String(100))
    salmo_texto = db.Column(db.Text)
    audio_salmo = db.Column(db.String(120), nullable=True)
    segunda_leitura_ref = db.Column(db.String(100), nullable=True)
    segunda_leitura_texto = db.Column(db.Text, nullable=True)
    audio_leitura2 = db.Column(db.String(120), nullable=True)
    evangelho_ref = db.Column(db.String(100))
    evangelho_texto = db.Column(db.Text)
    audio_evangelho = db.Column(db.String(120), nullable=True)

# --- MODELO QUE ESTAVA FALTANDO ---
class Popup(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    ativo = db.Column(db.Boolean, default=False)
    titulo = db.Column(db.String(120), nullable=False)
    conteudo = db.Column(db.Text, nullable=False)
    imagem_arquivo = db.Column(db.String(120), nullable=True)
    link_botao = db.Column(db.String(255), nullable=True)
    texto_botao = db.Column(db.String(50), nullable=True)

    def __repr__(self):
        return f'<Popup {self.titulo}>'