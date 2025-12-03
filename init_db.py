"""
Script para inicializar la base de datos y crear usuario administrador por defecto
"""
from app import app
from models import db, Usuario
from werkzeug.security import generate_password_hash

def init_database():
    """Inicializar base de datos y crear usuario administrador"""
    with app.app_context():
        # Crear todas las tablas
        db.create_all()
        
        # Verificar si ya existe un administrador
        admin = Usuario.query.filter_by(username='admin').first()
        
        if not admin:
            # Crear usuario administrador por defecto
            admin = Usuario(
                username='admin',
                email='admin@cpfp6.edu.ar',
                nombre='Administrador',
                apellido='Sistema',
                rol='administrador',
                activo=True
            )
            admin.set_password('admin123')  # Cambiar en producción
            db.session.add(admin)
            db.session.commit()
            print("✓ Usuario administrador creado:")
            print("  Usuario: admin")
            print("  Contraseña: admin123")
            print("  ⚠ IMPORTANTE: Cambiar la contraseña después del primer inicio de sesión")
        else:
            print("✓ La base de datos ya está inicializada")
            print("  Usuario administrador ya existe")

if __name__ == '__main__':
    init_database()

