# /comunidade_nsg/app/routes/admin.py
import os
from flask import render_template, flash, redirect, url_for, request, Blueprint, current_app
from flask_login import login_user, logout_user, current_user, login_required
from werkzeug.utils import secure_filename
from PIL import Image
from datetime import datetime

from app import db
from app.models import User, Noticia, Album, Foto, Video, Evento

bp = Blueprint('admin', __name__)

# --- FUNÇÕES AUXILIARES ---
def save_picture(form_picture, output_size=(800, 800)):
    """Redimensiona e salva uma imagem enviada, retornando seu nome de arquivo."""
    random_hex = os.urandom(8).hex()
    _, f_ext = os.path.splitext(form_picture.filename)
    picture_fn = random_hex + f_ext
    picture_path = os.path.join(current_app.config['UPLOAD_FOLDER'], picture_fn)
    try:
        i = Image.open(form_picture)
        i.thumbnail(output_size)
        i.save(picture_path)
    except Exception as e:
        print(f"Erro ao salvar a imagem: {e}")
        return None
    return picture_fn

# --- ROTAS DE AUTENTICAÇÃO E DASHBOARD ---
@bp.route('/')
@login_required
def index():
    return redirect(url_for('admin.dashboard'))

@bp.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('admin.dashboard'))
    if request.method == 'POST':
        user = User.query.filter_by(username=request.form.get('username')).first()
        if user is None or not user.check_password(request.form.get('password')):
            flash('Usuário ou senha inválidos.', 'danger')
            return redirect(url_for('admin.login'))
        login_user(user)
        return redirect(url_for('admin.dashboard'))
    return render_template('admin/login.html')

@bp.route('/logout')
def logout():
    logout_user()
    flash('Você foi desconectado.', 'info')
    return redirect(url_for('admin.login'))

@bp.route('/dashboard')
@login_required
def dashboard():
    return render_template('admin/dashboard.html')

# --- GERENCIAMENTO DE NOTÍCIAS (CRUD) ---
@bp.route('/noticias')
@login_required
def gerenciar_noticias():
    noticias = Noticia.query.order_by(Noticia.data_publicacao.desc()).all()
    return render_template('admin/gerenciar_noticias.html', noticias=noticias)

@bp.route('/noticia/nova', methods=['GET', 'POST'])
@login_required
def nova_noticia():
    if request.method == 'POST':
        imagem = request.files.get('imagem')
        filename = None
        if imagem and imagem.filename != '':
            filename = save_picture(imagem, output_size=(1200, 600))
        nova = Noticia(titulo=request.form.get('titulo'), conteudo=request.form.get('conteudo'), imagem_destaque=filename)
        db.session.add(nova)
        db.session.commit()
        flash('Notícia criada com sucesso!', 'success')
        return redirect(url_for('admin.gerenciar_noticias'))
    return render_template('admin/form_noticia.html', title="Nova Notícia")

@bp.route('/noticia/editar/<int:id>', methods=['GET', 'POST'])
@login_required
def editar_noticia(id):
    noticia = Noticia.query.get_or_404(id)
    if request.method == 'POST':
        noticia.titulo = request.form.get('titulo')
        noticia.conteudo = request.form.get('conteudo')
        imagem = request.files.get('imagem')
        if imagem and imagem.filename != '':
            if noticia.imagem_destaque:
                try: os.remove(os.path.join(current_app.config['UPLOAD_FOLDER'], noticia.imagem_destaque))
                except FileNotFoundError: pass
            noticia.imagem_destaque = save_picture(imagem, output_size=(1200, 600))
        db.session.commit()
        flash('Notícia atualizada com sucesso!', 'success')
        return redirect(url_for('admin.gerenciar_noticias'))
    return render_template('admin/form_noticia.html', title="Editar Notícia", noticia=noticia)

@bp.route('/noticia/excluir/<int:id>', methods=['POST'])
@login_required
def excluir_noticia(id):
    noticia = Noticia.query.get_or_404(id)
    if noticia.imagem_destaque:
        try: os.remove(os.path.join(current_app.config['UPLOAD_FOLDER'], noticia.imagem_destaque))
        except FileNotFoundError: pass
    db.session.delete(noticia)
    db.session.commit()
    flash('Notícia excluída com sucesso!', 'success')
    return redirect(url_for('admin.gerenciar_noticias'))

# --- GERENCIAMENTO DE EVENTOS (CRUD) ---
@bp.route('/eventos')
@login_required
def gerenciar_eventos():
    eventos = Evento.query.order_by(Evento.data_evento.asc()).all()
    return render_template('admin/gerenciar_eventos.html', eventos=eventos)

@bp.route('/evento/novo', methods=['GET', 'POST'])
@login_required
def novo_evento():
    if request.method == 'POST':
        data_str = request.form.get('data_evento')
        data_evento = datetime.strptime(data_str, '%Y-%m-%dT%H:%M') if data_str else None
        if not request.form.get('titulo') or not data_evento:
            flash('Título e Data do Evento são obrigatórios.', 'warning')
            return render_template('admin/form_evento.html', title="Novo Evento")
        novo = Evento(titulo=request.form.get('titulo'), descricao=request.form.get('descricao'), data_evento=data_evento)
        db.session.add(novo)
        db.session.commit()
        flash('Evento criado com sucesso!', 'success')
        return redirect(url_for('admin.gerenciar_eventos'))
    return render_template('admin/form_evento.html', title="Novo Evento")

@bp.route('/evento/editar/<int:id>', methods=['GET', 'POST'])
@login_required
def editar_evento(id):
    evento = Evento.query.get_or_404(id)
    if request.method == 'POST':
        evento.titulo = request.form.get('titulo')
        evento.descricao = request.form.get('descricao')
        data_str = request.form.get('data_evento')
        if data_str: evento.data_evento = datetime.strptime(data_str, '%Y-%m-%dT%H:%M')
        db.session.commit()
        flash('Evento atualizado com sucesso!', 'success')
        return redirect(url_for('admin.gerenciar_eventos'))
    data_para_form = evento.data_evento.strftime('%Y-%m-%dT%H:%M') if evento.data_evento else ''
    return render_template('admin/form_evento.html', title="Editar Evento", evento=evento, data_para_form=data_para_form)

@bp.route('/evento/excluir/<int:id>', methods=['POST'])
@login_required
def excluir_evento(id):
    evento = Evento.query.get_or_404(id)
    db.session.delete(evento)
    db.session.commit()
    flash('Evento excluído com sucesso!', 'success')
    return redirect(url_for('admin.gerenciar_eventos'))

# --- GERENCIAMENTO DE ÁLBUNS (CRUD) ---
@bp.route('/albuns')
@login_required
def gerenciar_albuns():
    albuns = Album.query.order_by(Album.id.desc()).all()
    return render_template('admin/gerenciar_albuns.html', albuns=albuns)

@bp.route('/album/novo', methods=['GET', 'POST'])
@login_required
def novo_album():
    if request.method == 'POST':
        titulo = request.form.get('titulo')
        descricao = request.form.get('descricao')
        if not titulo:
            flash('O título do álbum é obrigatório.', 'warning')
            return render_template('admin/form_album.html', title="Novo Álbum")
        novo = Album(titulo=titulo, descricao=descricao)
        db.session.add(novo)
        db.session.commit()
        flash('Álbum criado com sucesso! Agora adicione fotos a ele.', 'success')
        return redirect(url_for('admin.gerenciar_fotos', album_id=novo.id))
    return render_template('admin/form_album.html', title="Novo Álbum")

@bp.route('/album/editar/<int:id>', methods=['GET', 'POST'])
@login_required
def editar_album(id):
    album = Album.query.get_or_404(id)
    if request.method == 'POST':
        album.titulo = request.form.get('titulo')
        album.descricao = request.form.get('descricao')
        db.session.commit()
        flash('Álbum atualizado com sucesso!', 'success')
        return redirect(url_for('admin.gerenciar_albuns'))
    return render_template('admin/form_album.html', title="Editar Álbum", album=album)

@bp.route('/album/excluir/<int:id>', methods=['POST'])
@login_required
def excluir_album(id):
    album = Album.query.get_or_404(id)
    for foto in album.fotos:
        try: os.remove(os.path.join(current_app.config['UPLOAD_FOLDER'], foto.arquivo))
        except FileNotFoundError: pass
    db.session.delete(album)
    db.session.commit()
    flash('Álbum e todas as suas fotos foram excluídos com sucesso!', 'success')
    return redirect(url_for('admin.gerenciar_albuns'))

# --- GERENCIAMENTO DE FOTOS DENTRO DE UM ÁLBUM (VERSÃO CORRIGIDA) ---
@bp.route('/album/<int:album_id>/fotos', methods=['GET', 'POST'])
@login_required
def gerenciar_fotos(album_id):
    album = Album.query.get_or_404(album_id)
    
    if request.method == 'POST':
        fotos_enviadas = request.files.getlist('fotos')
        if not fotos_enviadas or fotos_enviadas[0].filename == '':
            flash('Nenhum arquivo de foto foi selecionado.', 'warning')
            return redirect(request.url)
        
        fotos_salvas = 0
        for foto_file in fotos_enviadas:
            if foto_file and foto_file.filename != '':
                filename = save_picture(foto_file, output_size=(1024, 768))
                
                if filename:
                    nova_foto = Foto(arquivo=filename, album_id=album.id)
                    db.session.add(nova_foto)
                    fotos_salvas += 1
                else:
                    flash(f'O arquivo "{foto_file.filename}" não pôde ser processado. Pode não ser uma imagem válida.', 'warning')
                    print(f"Falha ao processar o arquivo: {foto_file.filename}")

        if fotos_salvas > 0:
            db.session.commit()
            flash(f'{fotos_salvas} foto(s) adicionada(s) com sucesso!', 'success')
        
        return redirect(url_for('admin.gerenciar_fotos', album_id=album.id))
    
    return render_template('admin/gerenciar_fotos.html', album=album)

@bp.route('/foto/excluir/<int:id>', methods=['POST'])
@login_required
def excluir_foto(id):
    foto = Foto.query.get_or_404(id)
    album_id = foto.album_id
    try: os.remove(os.path.join(current_app.config['UPLOAD_FOLDER'], foto.arquivo))
    except FileNotFoundError: pass
    db.session.delete(foto)
    db.session.commit()
    flash('Foto excluída com sucesso!', 'success')
    return redirect(url_for('admin.gerenciar_fotos', album_id=album_id))
# /comunidade_nsg/app/routes/admin.py

# ... (todo o código anterior, incluindo o CRUD de Fotos) ...

# --- 8. GERENCIAMENTO DE VÍDEOS (CRUD) ---
@bp.route('/videos')
@login_required
def gerenciar_videos():
    videos = Video.query.order_by(Video.id.desc()).all()
    return render_template('admin/gerenciar_videos.html', videos=videos)

@bp.route('/video/novo', methods=['GET', 'POST'])
@login_required
def novo_video():
    if request.method == 'POST':
        titulo = request.form.get('titulo')
        url_video = request.form.get('url_video')
        descricao = request.form.get('descricao')

        if not titulo or not url_video:
            flash('Título e URL do Vídeo são obrigatórios.', 'warning')
            return render_template('admin/form_video.html', title="Novo Vídeo")

        novo = Video(titulo=titulo, url_video=url_video, descricao=descricao)
        db.session.add(novo)
        db.session.commit()
        flash('Vídeo cadastrado com sucesso!', 'success')
        return redirect(url_for('admin.gerenciar_videos'))
    return render_template('admin/form_video.html', title="Novo Vídeo")

@bp.route('/video/editar/<int:id>', methods=['GET', 'POST'])
@login_required
def editar_video(id):
    video = Video.query.get_or_404(id)
    if request.method == 'POST':
        video.titulo = request.form.get('titulo')
        video.url_video = request.form.get('url_video')
        video.descricao = request.form.get('descricao')
        db.session.commit()
        flash('Vídeo atualizado com sucesso!', 'success')
        return redirect(url_for('admin.gerenciar_videos'))
    return render_template('admin/form_video.html', title="Editar Vídeo", video=video)

@bp.route('/video/excluir/<int:id>', methods=['POST'])
@login_required
def excluir_video(id):
    video = Video.query.get_or_404(id)
    db.session.delete(video)
    db.session.commit()
    flash('Vídeo excluído com sucesso!', 'success')
    return redirect(url_for('admin.gerenciar_videos'))

# /comunidade_nsg/app/routes/admin.py

# ... (depois do CRUD de Vídeos) ...
from app.models import CarouselSlide # Adicione este import no topo do arquivo junto com os outros models

# --- 9. GERENCIAMENTO DO CARROSSEL ---
@bp.route('/carousel', methods=['GET', 'POST'])
@login_required
def gerenciar_carousel():
    if request.method == 'POST':
        imagem = request.files.get('imagem')
        if not imagem or imagem.filename == '':
            flash('Nenhum arquivo de imagem foi selecionado.', 'warning')
            return redirect(url_for('admin.gerenciar_carousel'))
        
        filename = save_picture(imagem, output_size=(1920, 800)) # Imagem maior para o banner
        if filename:
            titulo = request.form.get('titulo')
            legenda = request.form.get('legenda')
            novo_slide = CarouselSlide(imagem_arquivo=filename, titulo=titulo, legenda=legenda)
            db.session.add(novo_slide)
            db.session.commit()
            flash('Imagem adicionada ao carrossel com sucesso!', 'success')
        else:
            flash('Falha ao processar a imagem.', 'danger')
        return redirect(url_for('admin.gerenciar_carousel'))

    slides = CarouselSlide.query.order_by(CarouselSlide.id.desc()).all()
    return render_template('admin/gerenciar_carousel.html', slides=slides)

@bp.route('/carousel/excluir/<int:id>', methods=['POST'])
@login_required
def excluir_slide(id):
    slide = CarouselSlide.query.get_or_404(id)
    # Deleta o arquivo do disco
    try:
        os.remove(os.path.join(current_app.config['UPLOAD_FOLDER'], slide.imagem_arquivo))
    except FileNotFoundError:
        pass
    db.session.delete(slide)
    db.session.commit()
    flash('Imagem removida do carrossel com sucesso!', 'success')
    return redirect(url_for('admin.gerenciar_carousel'))

# /comunidade_nsg/app/routes/admin.py

# ... (depois do CRUD do Carrossel) ...
from app.models import Partner # Adicione este import no topo do arquivo junto com os outros models

# --- 10. GERENCIAMENTO DE PARCEIROS/APOIADORES ---
@bp.route('/parceiros', methods=['GET', 'POST'])
@login_required
def gerenciar_parceiros():
    if request.method == 'POST':
        logo = request.files.get('logo')
        nome = request.form.get('nome')
        link_site = request.form.get('link_site')

        if not logo or logo.filename == '' or not nome:
            flash('O nome e o logo do parceiro são obrigatórios.', 'warning')
            return redirect(url_for('admin.gerenciar_parceiros'))

        filename = save_picture(logo, output_size=(400, 400)) # Tamanho bom para logos
        if filename:
            novo_parceiro = Partner(nome=nome, logo_arquivo=filename, link_site=link_site)
            db.session.add(novo_parceiro)
            db.session.commit()
            flash('Parceiro adicionado com sucesso!', 'success')
        else:
            flash('Falha ao processar a imagem do logo.', 'danger')
        return redirect(url_for('admin.gerenciar_parceiros'))

    parceiros = Partner.query.order_by(Partner.nome.asc()).all()
    return render_template('admin/gerenciar_parceiros.html', parceiros=parceiros)

@bp.route('/parceiro/excluir/<int:id>', methods=['POST'])
@login_required
def excluir_parceiro(id):
    parceiro = Partner.query.get_or_404(id)
    try:
        os.remove(os.path.join(current_app.config['UPLOAD_FOLDER'], parceiro.logo_arquivo))
    except FileNotFoundError:
        pass
    db.session.delete(parceiro)
    db.session.commit()
    flash('Parceiro removido com sucesso!', 'success')
    return redirect(url_for('admin.gerenciar_parceiros'))