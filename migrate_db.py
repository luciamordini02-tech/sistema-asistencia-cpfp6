"""
Script para inicializar Flask-Migrate y crear/actualizar la base de datos
Ejecutar: python migrate_db.py
"""
from app import app, db
from flask_migrate import init, migrate, upgrade
import os

def setup_migrations():
    """Configurar migraciones y aplicar cambios"""
    with app.app_context():
        # Verificar si ya existe la carpeta migrations
        migrations_dir = os.path.join(os.path.dirname(__file__), 'migrations')
        
        if not os.path.exists(migrations_dir):
            print("Inicializando Flask-Migrate...")
            init()
            print("✓ Flask-Migrate inicializado")
        else:
            print("✓ Flask-Migrate ya está configurado")
        
        # Crear migración para los cambios actuales
        print("\nCreando migración...")
        try:
            migrate(message='Hacer email opcional en usuarios')
            print("✓ Migración creada")
        except Exception as e:
            if "Target database is not up to date" in str(e):
                print("⚠ Hay migraciones pendientes. Aplicando migraciones existentes primero...")
                upgrade()
                migrate(message='Hacer email opcional en usuarios')
                print("✓ Migración creada")
            else:
                print(f"⚠ {e}")
        
        # Aplicar migraciones
        print("\nAplicando migraciones...")
        upgrade()
        print("✓ Migraciones aplicadas correctamente")
        
        print("\n✓ Base de datos actualizada correctamente")

if __name__ == '__main__':
    setup_migrations()

