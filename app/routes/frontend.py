# /comunidade_nsg/app/routes/frontend.py
from flask import render_template, Blueprint, redirect, url_for
from app.models import Noticia, Album, Video, Evento, CarouselSlide, Partner, LiturgiaDiaria
from datetime import datetime, date, timedelta

bp = Blueprint('frontend', __name__)

@bp.route('/')
def index():
    ultimas_noticias = Noticia.query.order_by(Noticia.data_publicacao.desc()).limit(3).all()
    proximos_eventos = Evento.query.filter(Evento.data_evento >= datetime.utcnow()).order_by(Evento.data_evento.asc()).limit(3).all()
    albuns_recentes = Album.query.order_by(Album.id.desc()).limit(3).all()
    videos_recentes = Video.query.order_by(Video.id.desc()).limit(3).all()
    slides = CarouselSlide.query.order_by(CarouselSlide.id.desc()).all()
    parceiros = Partner.query.all()
    
    return render_template('frontend/index.html', 
                           noticias=ultimas_noticias,
                           eventos=proximos_eventos,
                           albuns=albuns_recentes,
                           videos=videos_recentes,
                           slides=slides,
                           parceiros=parceiros)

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

@bp.route('/galeria/<int:id>')
def album_detalhe(id):
    album = Album.query.get_or_404(id)
    return render_template('frontend/album_detalhe.html', album=album)

@bp.route('/videos')
def videos():
    todos_videos = Video.query.order_by(Video.id.desc()).all()
    return render_template('frontend/videos.html', videos=todos_videos)

@bp.route('/calendario')
def calendario():
    eventos = Evento.query.order_by(Evento.data_evento.asc()).all()
    return render_template('frontend/calendario.html', eventos=eventos)

@bp.route('/sobre')
def sobre():
    return render_template('frontend/sobre.html')

# --- ROTAS DA LITURGIA DIÁRIA ---
@bp.route('/liturgia')
def liturgia():
    hoje_str = date.today().strftime('%Y-%m-%d')
    return redirect(url_for('frontend.liturgia_por_data', data_str=hoje_str))

@bp.route('/liturgia/<data_str>')
def liturgia_por_data(data_str):
    try:
        data_selecionada = datetime.strptime(data_str, '%Y-%m-%d').date()
    except ValueError:
        return "Data inválida", 404

    liturgia = LiturgiaDiaria.query.filter_by(data_liturgia=data_selecionada).first()

    dia_anterior = (data_selecionada - timedelta(days=1)).strftime('%Y-%m-%d')
    proximo_dia = (data_selecionada + timedelta(days=1)).strftime('%Y-%m-%d')
    
    return render_template('frontend/liturgia_diaria.html', 
                           liturgia=liturgia, 
                           data_selecionada=data_selecionada,
                           dia_anterior=dia_anterior,
                           proximo_dia=proximo_dia)