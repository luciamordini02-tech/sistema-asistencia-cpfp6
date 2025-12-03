"""
Adaptador de Google Sheets como base de datos
Reemplaza SQLAlchemy para trabajar con Google Sheets
"""
import gspread
from google.oauth2.service_account import Credentials
import os
from datetime import datetime
from typing import List, Dict, Optional, Any
import json
from dotenv import load_dotenv

# Cargar variables de entorno desde .env
load_dotenv()

class GoogleSheetsDB:
    """Clase para gestionar la base de datos en Google Sheets"""
    
    def __init__(self):
        """Inicializar conexión con Google Sheets"""
        self.scope = [
            "https://www.googleapis.com/auth/spreadsheets",
            "https://www.googleapis.com/auth/drive"
        ]
        self.credentials = None
        self.client = None
        self.spreadsheet = None
        self._init_connection()
    
    def _init_connection(self):
        """Inicializar conexión con Google Sheets API"""
        try:
            # Obtener credenciales desde variable de entorno (JSON string o path)
            creds_json = os.environ.get('GOOGLE_CREDENTIALS_JSON')
            
            if not creds_json:
                raise ValueError("GOOGLE_CREDENTIALS_JSON no está configurado")
            
            # Si es un path, leer el archivo; si no, parsear el JSON string
            if os.path.exists(creds_json):
                creds_dict = json.load(open(creds_json))
            else:
                creds_dict = json.loads(creds_json)
            
            self.credentials = Credentials.from_service_account_info(
                creds_dict, scopes=self.scope
            )
            self.client = gspread.authorize(self.credentials)
            
            # Obtener ID del spreadsheet desde variable de entorno
            spreadsheet_id = os.environ.get('GOOGLE_SPREADSHEET_ID')
            if not spreadsheet_id:
                raise ValueError("GOOGLE_SPREADSHEET_ID no está configurado")
            
            self.spreadsheet = self.client.open_by_key(spreadsheet_id)
            
        except Exception as e:
            print(f"Error al conectar con Google Sheets: {e}")
            raise
    
    def get_worksheet(self, sheet_name: str, create_if_missing: bool = True):
        """Obtener una hoja de cálculo por nombre"""
        try:
            return self.spreadsheet.worksheet(sheet_name)
        except gspread.exceptions.WorksheetNotFound:
            if create_if_missing:
                return self.spreadsheet.add_worksheet(
                    title=sheet_name, rows=1000, cols=20
                )
            raise
    
    def init_tables(self):
        """Inicializar todas las hojas necesarias con sus encabezados"""
        sheets_config = {
            'usuarios': ['id', 'username', 'email', 'password_hash', 'nombre', 'apellido', 'rol', 'activo', 'fecha_creacion'],
            'cursos': ['id', 'nombre', 'codigo', 'descripcion', 'profesor_id', 'activo', 'fecha_creacion'],
            'alumnos': ['id', 'dni', 'nombre', 'apellido', 'email', 'telefono', 'activo', 'fecha_creacion'],
            'alumno_curso': ['id', 'alumno_id', 'curso_id', 'fecha_inscripcion'],
            'asistencias': ['id', 'curso_id', 'alumno_id', 'fecha', 'presente', 'observaciones', 'usuario_carga_id', 'fecha_carga']
        }
        
        for sheet_name, headers in sheets_config.items():
            try:
                worksheet = self.get_worksheet(sheet_name, create_if_missing=True)
                # Verificar si ya tiene datos
                existing_data = worksheet.get_all_values()
                if len(existing_data) == 0:
                    # Solo agregar headers si la hoja está vacía
                    worksheet.append_row(headers)
                    print(f"✓ Hoja '{sheet_name}' inicializada")
                else:
                    print(f"✓ Hoja '{sheet_name}' ya existe")
            except Exception as e:
                print(f"Error al inicializar hoja '{sheet_name}': {e}")
    
    # Métodos CRUD genéricos
    def get_all(self, sheet_name: str, filters: Optional[Dict] = None) -> List[Dict]:
        """Obtener todos los registros de una hoja"""
        worksheet = self.get_worksheet(sheet_name)
        records = worksheet.get_all_records()
        
        if filters:
            for key, value in filters.items():
                records = [r for r in records if r.get(key) == value]
        
        return records
    
    def get_by_id(self, sheet_name: str, record_id: int) -> Optional[Dict]:
        """Obtener un registro por ID"""
        worksheet = self.get_worksheet(sheet_name)
        records = worksheet.get_all_records()
        
        for record in records:
            if int(record.get('id', 0)) == record_id:
                return record
        return None
    
    def create(self, sheet_name: str, data: Dict) -> int:
        """Crear un nuevo registro"""
        worksheet = self.get_worksheet(sheet_name)
        records = worksheet.get_all_records()
        
        # Generar nuevo ID
        if records:
            new_id = max([int(r.get('id', 0)) for r in records]) + 1
        else:
            new_id = 1
        
        data['id'] = new_id
        if 'fecha_creacion' not in data:
            data['fecha_creacion'] = datetime.utcnow().isoformat()
        
        # Convertir valores a string para Google Sheets
        row = [str(data.get(h, '')) for h in worksheet.row_values(1)]
        worksheet.append_row(row)
        
        return new_id
    
    def update(self, sheet_name: str, record_id: int, data: Dict) -> bool:
        """Actualizar un registro existente"""
        worksheet = self.get_worksheet(sheet_name)
        records = worksheet.get_all_records()
        
        for idx, record in enumerate(records, start=2):  # Empezar en 2 (después del header)
            if int(record.get('id', 0)) == record_id:
                # Actualizar campos
                headers = worksheet.row_values(1)
                for key, value in data.items():
                    if key in headers:
                        col_idx = headers.index(key) + 1
                        worksheet.update_cell(idx, col_idx, str(value))
                return True
        return False
    
    def delete(self, sheet_name: str, record_id: int) -> bool:
        """Eliminar un registro (soft delete marcando activo=False)"""
        return self.update(sheet_name, record_id, {'activo': False})
    
    def query(self, sheet_name: str, **filters) -> List[Dict]:
        """Consultar registros con filtros"""
        return self.get_all(sheet_name, filters)

# Instancia global (lazy initialization)
_db_instance = None

def get_db():
    """Obtener instancia de la base de datos (lazy initialization)"""
    global _db_instance
    if _db_instance is None:
        _db_instance = GoogleSheetsDB()
    return _db_instance

# Para compatibilidad con código existente
# No inicializar automáticamente para evitar errores al importar
# Se inicializará cuando se use por primera vez
db = None

def _init_db_if_needed():
    """Inicializar db si no está inicializado"""
    global db
    if db is None:
        db = GoogleSheetsDB()
    return db

