# /comunidade_nsg/app/routes/admin.py
import os
from flask import render_template, flash, redirect, url_for, request, Blueprint, current_app
from flask_login import login_user, logout_user, current_user, login_required
from werkzeug.utils import secure_filename
from PIL import Image
from datetime import datetime

from app import db
from app.models import User, Noticia, Album, Foto, Video, Evento, CarouselSlide, Partner, LiturgiaDiaria, Popup

bp = Blueprint('admin', __name__)


# --- FUNÇÕES AUXILIARES ---
def save_picture(form_picture, output_size=(800, 800)):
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

def save_audio(form_audio):
    random_hex = os.urandom(8).hex()
    _, f_ext = os.path.splitext(form_audio.filename)
    audio_fn = random_hex + f_ext
    audio_path = os.path.join(current_app.config['UPLOAD_FOLDER'], audio_fn)
    try:
        form_audio.save(audio_path)
    except Exception as e:
        print(f"Erro ao salvar o áudio: {e}")
        return None
    return audio_fn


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


# --- GERENCIAMENTO DE NOTÍCIAS ---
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


# --- GERENCIAMENTO DE EVENTOS ---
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


# --- GERENCIAMENTO DE ÁLBUNS E FOTOS ---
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


# --- GERENCIAMENTO DE VÍDEOS ---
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


# --- GERENCIAMENTO DO CARROSSEL ---
@bp.route('/carousel', methods=['GET', 'POST'])
@login_required
def gerenciar_carousel():
    if request.method == 'POST':
        imagem = request.files.get('imagem')
        if not imagem or imagem.filename == '':
            flash('Nenhum arquivo de imagem foi selecionado.', 'warning')
            return redirect(url_for('admin.gerenciar_carousel'))
        filename = save_picture(imagem, output_size=(1920, 800))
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
    try:
        os.remove(os.path.join(current_app.config['UPLOAD_FOLDER'], slide.imagem_arquivo))
    except FileNotFoundError:
        pass
    db.session.delete(slide)
    db.session.commit()
    flash('Imagem removida do carrossel com sucesso!', 'success')
    return redirect(url_for('admin.gerenciar_carousel'))


# --- GERENCIAMENTO DE PARCEIROS/APOIADORES ---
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
        filename = save_picture(logo, output_size=(400, 400))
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


# --- GERENCIAMENTO DA LITURGIA DIÁRIA ---
@bp.route('/liturgias')
@login_required
def gerenciar_liturgias():
    liturgias = LiturgiaDiaria.query.order_by(LiturgiaDiaria.data_liturgia.desc()).all()
    return render_template('admin/gerenciar_liturgias.html', liturgias=liturgias)

@bp.route('/liturgia/nova', methods=['GET', 'POST'])
@login_required
def nova_liturgia():
    if request.method == 'POST':
        data_str = request.form.get('data_liturgia')
        data_obj = datetime.strptime(data_str, '%Y-%m-%d').date() if data_str else None
        existente = LiturgiaDiaria.query.filter_by(data_liturgia=data_obj).first()
        if existente:
            flash(f'Já existe uma liturgia para a data {data_obj.strftime("%d/%m/%Y")}.', 'danger')
            return redirect(url_for('admin.gerenciar_liturgias'))

        nova = LiturgiaDiaria(
            data_liturgia=data_obj,
            cor_liturgica=request.form.get('cor_liturgica'),
            titulo_celebracao=request.form.get('titulo_celebracao'),
            primeira_leitura_ref=request.form.get('primeira_leitura_ref'),
            primeira_leitura_texto=request.form.get('primeira_leitura_texto'),
            salmo_ref=request.form.get('salmo_ref'),
            salmo_texto=request.form.get('salmo_texto'),
            segunda_leitura_ref=request.form.get('segunda_leitura_ref'),
            segunda_leitura_texto=request.form.get('segunda_leitura_texto'),
            evangelho_ref=request.form.get('evangelho_ref'),
            evangelho_texto=request.form.get('evangelho_texto')
        )
        if 'audio_leitura1' in request.files and request.files['audio_leitura1'].filename != '':
            nova.audio_leitura1 = save_audio(request.files['audio_leitura1'])
        if 'audio_salmo' in request.files and request.files['audio_salmo'].filename != '':
            nova.audio_salmo = save_audio(request.files['audio_salmo'])
        if 'audio_leitura2' in request.files and request.files['audio_leitura2'].filename != '':
            nova.audio_leitura2 = save_audio(request.files['audio_leitura2'])
        if 'audio_evangelho' in request.files and request.files['audio_evangelho'].filename != '':
            nova.audio_evangelho = save_audio(request.files['audio_evangelho'])

        db.session.add(nova)
        db.session.commit()
        flash('Liturgia cadastrada com sucesso!', 'success')
        return redirect(url_for('admin.gerenciar_liturgias'))
    return render_template('admin/form_liturgia.html', title="Nova Liturgia")

@bp.route('/liturgia/editar/<int:id>', methods=['GET', 'POST'])
@login_required
def editar_liturgia(id):
    liturgia = LiturgiaDiaria.query.get_or_404(id)
    if request.method == 'POST':
        liturgia.cor_liturgica = request.form.get('cor_liturgica')
        liturgia.titulo_celebracao = request.form.get('titulo_celebracao')
        liturgia.primeira_leitura_ref = request.form.get('primeira_leitura_ref')
        liturgia.primeira_leitura_texto = request.form.get('primeira_leitura_texto')
        liturgia.salmo_ref = request.form.get('salmo_ref')
        liturgia.salmo_texto = request.form.get('salmo_texto')
        liturgia.segunda_leitura_ref = request.form.get('segunda_leitura_ref')
        liturgia.segunda_leitura_texto = request.form.get('segunda_leitura_texto')
        liturgia.evangelho_ref = request.form.get('evangelho_ref')
        liturgia.evangelho_texto = request.form.get('evangelho_texto')

        if 'audio_leitura1' in request.files and request.files['audio_leitura1'].filename != '':
            liturgia.audio_leitura1 = save_audio(request.files['audio_leitura1'])
        if 'audio_salmo' in request.files and request.files['audio_salmo'].filename != '':
            liturgia.audio_salmo = save_audio(request.files['audio_salmo'])
        if 'audio_leitura2' in request.files and request.files['audio_leitura2'].filename != '':
            liturgia.audio_leitura2 = save_audio(request.files['audio_leitura2'])
        if 'audio_evangelho' in request.files and request.files['audio_evangelho'].filename != '':
            liturgia.audio_evangelho = save_audio(request.files['audio_evangelho'])

        db.session.commit()
        flash('Liturgia atualizada com sucesso!', 'success')
        return redirect(url_for('admin.gerenciar_liturgias'))
    return render_template('admin/form_liturgia.html', title="Editar Liturgia", liturgia=liturgia)

@bp.route('/liturgia/excluir/<int:id>', methods=['POST'])
@login_required
def excluir_liturgia(id):
    liturgia = LiturgiaDiaria.query.get_or_404(id)
    if liturgia.audio_leitura1:
        try: os.remove(os.path.join(current_app.config['UPLOAD_FOLDER'], liturgia.audio_leitura1))
        except FileNotFoundError: pass
    if liturgia.audio_salmo:
        try: os.remove(os.path.join(current_app.config['UPLOAD_FOLDER'], liturgia.audio_salmo))
        except FileNotFoundError: pass
    if liturgia.audio_leitura2:
        try: os.remove(os.path.join(current_app.config['UPLOAD_FOLDER'], liturgia.audio_leitura2))
        except FileNotFoundError: pass
    if liturgia.audio_evangelho:
        try: os.remove(os.path.join(current_app.config['UPLOAD_FOLDER'], liturgia.audio_evangelho))
        except FileNotFoundError: pass
        
    db.session.delete(liturgia)
    db.session.commit()
    flash('Liturgia excluída com sucesso!', 'success')
    return redirect(url_for('admin.gerenciar_liturgias'))


# --- GERENCIAMENTO DO POP-UP ---
@bp.route('/popup', methods=['GET', 'POST'])
@login_required
def gerenciar_popup():
    popup = Popup.query.first()
    if not popup:
        popup = Popup(titulo="Seu Título Aqui", conteudo="Conteúdo do seu aviso.")
        db.session.add(popup)
        db.session.commit()
    if request.method == 'POST':
        popup.ativo = 'ativo' in request.form
        popup.titulo = request.form.get('titulo')
        popup.conteudo = request.form.get('conteudo')
        popup.link_botao = request.form.get('link_botao')
        popup.texto_botao = request.form.get('texto_botao')
        imagem = request.files.get('imagem')
        if imagem and imagem.filename != '':
            if popup.imagem_arquivo:
                try: os.remove(os.path.join(current_app.config['UPLOAD_FOLDER'], popup.imagem_arquivo))
                except FileNotFoundError: pass
            popup.imagem_arquivo = save_picture(imagem, output_size=(800, 400))
        db.session.commit()
        flash('Pop-up atualizado com sucesso!', 'success')
        return redirect(url_for('admin.gerenciar_popup'))
    return render_template('admin/gerenciar_popup.html', popup=popup)

@bp.route('/popup/remover-imagem', methods=['POST'])
@login_required
def remover_imagem_popup():
    popup = Popup.query.first_or_404()
    if popup.imagem_arquivo:
        try: os.remove(os.path.join(current_app.config['UPLOAD_FOLDER'], popup.imagem_arquivo))
        except FileNotFoundError: pass
        popup.imagem_arquivo = None
        db.session.commit()
        flash('Imagem do pop-up removida.', 'info')
    return redirect(url_for('admin.gerenciar_popup'))
# --- GERENCIAMENTO DE USUÁRIOS ---
@bp.route('/usuarios')
@login_required
def gerenciar_usuarios():
    users = User.query.all()
    return render_template('admin/gerenciar_usuarios.html', users=users)

@bp.route('/usuario/novo', methods=['GET', 'POST'])
@login_required
def novo_usuario():
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        
        if User.query.filter_by(username=username).first():
            flash('Este nome de usuário já existe.', 'danger')
            return redirect(url_for('admin.novo_usuario'))
            
        new_user = User(username=username)
        new_user.set_password(password)
        db.session.add(new_user)
        db.session.commit()
        flash('Usuário criado com sucesso!', 'success')
        return redirect(url_for('admin.gerenciar_usuarios'))
        
    return render_template('admin/form_usuario.html', title="Novo Usuário")

@bp.route('/usuario/editar/<int:id>', methods=['GET', 'POST'])
@login_required
def editar_usuario(id):
    user = User.query.get_or_404(id)
    if request.method == 'POST':
        new_password = request.form.get('password')
        if new_password:
            user.set_password(new_password)
            flash('Senha do usuário atualizada com sucesso!', 'success')
        
        db.session.commit()
        return redirect(url_for('admin.gerenciar_usuarios'))
        
    return render_template('admin/form_usuario.html', title="Editar Usuário", user=user)

@bp.route('/usuario/excluir/<int:id>', methods=['POST'])
@login_required
def excluir_usuario(id):
    user_to_delete = User.query.get_or_404(id)
    if user_to_delete.id == current_user.id:
        flash('Você não pode excluir seu próprio usuário.', 'danger')
        return redirect(url_for('admin.gerenciar_usuarios'))
        
    db.session.delete(user_to_delete)
    db.session.commit()
    flash('Usuário excluído com sucesso!', 'success')
    return redirect(url_for('admin.gerenciar_usuarios'))

@bp.route('/trocar_senha', methods=['GET', 'POST'])
@login_required
def trocar_senha():
    if request.method == 'POST':
        current_password = request.form.get('current_password')
        new_password = request.form.get('new_password')
        
        if not current_user.check_password(current_password):
            flash('A senha atual está incorreta.', 'danger')
            return redirect(url_for('admin.trocar_senha'))
            
        current_user.set_password(new_password)
        db.session.commit()
        flash('Sua senha foi alterada com sucesso!', 'success')
        return redirect(url_for('admin.dashboard'))
        
    return render_template('admin/trocar_senha.html')