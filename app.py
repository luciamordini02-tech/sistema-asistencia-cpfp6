from flask import Flask
from flask_login import LoginManager
from flask_migrate import Migrate
from config import Config
from models import db, Usuario
from routes import routes

# Crear aplicación Flask
app = Flask(__name__)
app.config.from_object(Config)

# Inicializar extensiones
db.init_app(app)
migrate = Migrate(app, db)  # Configurar Flask-Migrate
login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'routes.login'
login_manager.login_message = 'Por favor, inicie sesión para acceder a esta página.'
login_manager.login_message_category = 'info'

# Registrar blueprint
app.register_blueprint(routes)


@login_manager.user_loader
def load_user(user_id):
    """Cargar usuario para Flask-Login"""
    return Usuario.query.get(int(user_id))


def init_db():
    """Inicializar base de datos"""
    with app.app_context():
        db.create_all()


# Las tablas se crean mediante migraciones (Flask-Migrate)
# Para crear/actualizar la base de datos, ejecuta:
# flask db upgrade

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)

