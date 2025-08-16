# /comunidade_nsg/app/routes/frontend.py
from flask import render_template, Blueprint
from app.models import Noticia, Album, Video, Evento
from datetime import datetime

bp = Blueprint('frontend', __name__)

@bp.route('/')
def index():
    ultimas_noticias = Noticia.query.order_by(Noticia.data_publicacao.desc()).limit(3).all()
    proximos_eventos = Evento.query.filter(Evento.data_evento >= datetime.utcnow()).order_by(Evento.data_evento.asc()).limit(3).all()
    # --- VERIFIQUE ESTA LINHA ---
    albuns_recentes = Album.query.order_by(Album.id.desc()).limit(3).all()
    # ---------------------------
    return render_template('frontend/index.html', 
                           noticias=ultimas_noticias, 
                           eventos=proximos_eventos,
                           albuns=albuns_recentes)

@bp.route('/noticias')
def noticias():
    todas_noticias = Noticia.query.order_by(Noticia.data_publicacao.desc()).all()
    return render_template('frontend/noticias.html', noticias=todas_noticias)

@bp.route('/noticias/<int:id>')
def noticia_detalhe(id):
    noticia = Noticia.query.get_or_404(id)
    return render_template('frontend/noticia_detalhe.html', noticia=noticia)

@bp.route('/galeria')
def galeria():
    albuns = Album.query.order_by(Album.id.desc()).all()
    return render_template('frontend/galeria.html', albuns=albuns) 

# ROTA CRÍTICA PARA A GALERIA DE ÁLBUNS
@bp.route('/galeria/<int:id>')
def album_detalhe(id):
    album = Album.query.get_or_404(id)
    return render_template('frontend/album_detalhe.html', album=album)

@bp.route('/videos')
def videos():
    return render_template('frontend/videos.html')

@bp.route('/calendario')
def calendario():
    eventos = Evento.query.order_by(Evento.data_evento.asc()).all()
    return render_template('frontend/calendario.html', eventos=eventos)

@bp.route('/sobre')
def sobre():
    return render_template('frontend/sobre.html')