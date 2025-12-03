"""
Script para configurar Google Sheets como base de datos
Ejecutar: python setup_google_sheets.py
"""
import os
import json
from dotenv import load_dotenv

# Cargar variables de entorno antes de importar
load_dotenv()

from google_sheets_db import GoogleSheetsDB

def setup_google_sheets():
    """Configurar Google Sheets y crear las hojas necesarias"""
    print("=" * 60)
    print("Configuración de Google Sheets como Base de Datos")
    print("=" * 60)
    
    # Verificar variables de entorno
    if not os.environ.get('GOOGLE_CREDENTIALS_JSON'):
        print("\n❌ Error: GOOGLE_CREDENTIALS_JSON no está configurado")
        print("\nPasos para configurar:")
        print("1. Ve a https://console.cloud.google.com/")
        print("2. Crea un nuevo proyecto o selecciona uno existente")
        print("3. Habilita Google Sheets API y Google Drive API")
        print("4. Crea una cuenta de servicio:")
        print("   - Ve a 'IAM & Admin' > 'Service Accounts'")
        print("   - Crea una nueva cuenta de servicio")
        print("   - Descarga el archivo JSON de credenciales")
        print("5. Configura la variable de entorno GOOGLE_CREDENTIALS_JSON")
        print("   con el contenido del archivo JSON o la ruta al archivo")
        return False
    
    if not os.environ.get('GOOGLE_SPREADSHEET_ID'):
        print("\n❌ Error: GOOGLE_SPREADSHEET_ID no está configurado")
        print("\nPasos para obtener el ID:")
        print("1. Crea un nuevo Google Sheet o abre uno existente")
        print("2. El ID está en la URL: https://docs.google.com/spreadsheets/d/ID_AQUI/edit")
        print("3. Configura la variable de entorno GOOGLE_SPREADSHEET_ID con ese ID")
        return False
    
    try:
        print("\nConectando con Google Sheets...")
        gs_db = GoogleSheetsDB()
        print("✓ Conexión exitosa")
        
        print("\nInicializando hojas de cálculo...")
        gs_db.init_tables()
        print("\n✓ Configuración completada")
        
        print("\n" + "=" * 60)
        print("¡Google Sheets está listo para usar!")
        print("=" * 60)
        return True
        
    except Exception as e:
        print(f"\n❌ Error: {e}")
        return False

if __name__ == '__main__':
    setup_google_sheets()

