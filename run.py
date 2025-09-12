# /comunidade_nsg/run.py
from app import create_app, db
from app.models import User

app = create_app()

@app.shell_context_processor
def make_shell_context():
    """Permite usar 'flask shell' com objetos pré-importados."""
    return {'db': db, 'User': User}
# -----------------------------------------------------------------------------
# 6. INICIALIZAÇÃO DO SERVIDOR
# -----------------------------------------------------------------------------
if __name__ == '__main__':
    with app.app_context():
        db.create_all()
        if not db.session.execute(db.select(User).where(User.username == 'admin')).scalar():
            print("A criar utilizador administrador padrão...")
            admin_user = User(username='admin')
            admin_user.set_password('admin')
            db.session.add(admin_user)
            db.session.commit()
            print("Utilizador 'admin' com palavra-passe 'admin' criado com sucesso.")
    app.run(host='0.0.0.0', port=5000, debug=True)