# Sistema de Gestión de Asistencia - CPFP N°6

## Pila Tecnológica

### Backend
- **Flask**: Framework web ligero y flexible para Python
- **SQLAlchemy**: ORM para gestión de base de datos
- **Flask-Login**: Manejo de sesiones de usuario
- **Flask-Bcrypt**: Encriptación de contraseñas
- **Flask-WTF**: Manejo de formularios con protección CSRF

### Base de Datos
- **PostgreSQL**: Base de datos relacional (compatible con Cloud SQL de GCP)
- **SQLAlchemy**: ORM para abstracción de base de datos

### Frontend
- **Bootstrap 5**: Framework CSS para UI/UX moderna y responsive
- **JavaScript Vanilla**: Para interactividad del cliente
- **HTML5/CSS3**: Estructura y estilos

### Despliegue
- **Render**: Plataforma de despliegue continuo (CI/CD)
- **PostgreSQL**: Base de datos en la nube (Render o Cloud SQL)

## Estructura del Proyecto

```
Aplicación/
├── app.py                 # Aplicación principal Flask
├── models.py              # Modelos de base de datos
├── routes.py              # Rutas de la aplicación
├── auth.py                # Funciones de autenticación
├── forms.py               # Formularios WTForms
├── config.py              # Configuración de la aplicación
├── requirements.txt       # Dependencias Python
├── render.yaml            # Configuración para Render
├── .env.example           # Ejemplo de variables de entorno
├── templates/             # Plantillas HTML
│   ├── base.html
│   ├── login.html
│   ├── dashboard_profesor.html
│   ├── cargar_asistencia.html
│   ├── admin_dashboard.html
│   ├── gestion_cursos.html
│   └── gestion_alumnos.html
└── static/                # Archivos estáticos
    ├── css/
    │   └── style.css
    └── js/
        └── main.js
```

## Instalación y Configuración

1. Clonar el repositorio
2. Crear un entorno virtual: `python -m venv venv`
3. Activar el entorno virtual:
   - Windows: `venv\Scripts\activate`
   - Linux/Mac: `source venv/bin/activate`
4. Instalar dependencias: `pip install -r requirements.txt`
5. Configurar variables de entorno:
   - Copiar `env.example.txt` a `.env`
   - Configurar `DATABASE_URL` con la conexión a PostgreSQL
   - Configurar `SECRET_KEY` con una clave segura
6. Inicializar la base de datos: `python init_db.py`
   - Esto creará las tablas y un usuario administrador por defecto:
     - Usuario: `admin`
     - Contraseña: `admin123` (cambiar después del primer login)
7. Ejecutar la aplicación: `python app.py`
8. Acceder a la aplicación en: `http://localhost:5000`

## Roles del Sistema

- **Administrador**: Gestión completa de cursos, alumnos y usuarios
- **Profesor**: Carga de asistencia de alumnos en sus cursos asignados

## Funcionalidades

### Módulo de Autenticación
- Login seguro con encriptación de contraseñas
- Control de acceso basado en roles
- Sesiones seguras

### Módulo de Profesor
- Selección de curso
- Carga de asistencia diaria
- Visualización de historial de asistencias

### Módulo de Administración
- Gestión de cursos (crear, editar, eliminar)
- Gestión de alumnos (crear, editar, eliminar, asignar a cursos)
- Gestión de usuarios (crear profesores y administradores)
- Visualización de reportes de asistencia

