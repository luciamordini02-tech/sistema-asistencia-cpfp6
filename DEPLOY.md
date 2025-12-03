# Guía de Despliegue - Sistema de Asistencia CPFP N°6

## Despliegue en Render

### Prerrequisitos
1. Cuenta en Render (https://render.com)
2. Repositorio Git (GitHub, GitLab, etc.)
3. Base de datos PostgreSQL (puede ser la de Render o Cloud SQL de GCP)

### Pasos para Despliegue

#### 1. Preparar el Repositorio
```bash
git init
git add .
git commit -m "Initial commit - Sistema de Asistencia CPFP N°6"
git remote add origin <url-de-tu-repositorio>
git push -u origin main
```

#### 2. Crear Base de Datos en Render
1. En el dashboard de Render, ir a "New" > "PostgreSQL"
2. Configurar:
   - Name: `asistencia-db`
   - Database: `asistencia_db`
   - User: `asistencia_user`
   - Plan: Free (o el plan que prefieras)
3. Guardar la connection string que se genera

#### 3. Crear Servicio Web en Render
1. En el dashboard de Render, ir a "New" > "Web Service"
2. Conectar tu repositorio Git
3. Configurar:
   - **Name**: `sistema-asistencia-cpfp6`
   - **Environment**: `Python 3`
   - **Build Command**: `pip install -r requirements.txt`
   - **Start Command**: `gunicorn app:app`
   - **Plan**: Free (o el plan que prefieras)

#### 4. Configurar Variables de Entorno
En la sección "Environment" del servicio web, agregar:

- `SECRET_KEY`: Generar una clave secreta segura (puedes usar: `python -c "import secrets; print(secrets.token_hex(32))"`)
- `DATABASE_URL`: Usar la connection string de la base de datos PostgreSQL creada
- `SESSION_COOKIE_SECURE`: `true` (para HTTPS)
- `PYTHON_VERSION`: `3.11.0`

#### 5. Inicializar la Base de Datos
Después del primer despliegue, ejecutar el script de inicialización:

**Opción A: Desde el shell de Render**
1. Ir a "Shell" en el servicio web
2. Ejecutar: `python init_db.py`

**Opción B: Desde local (conectado a la BD de producción)**
1. Configurar `DATABASE_URL` en tu `.env` local con la connection string de producción
2. Ejecutar: `python init_db.py`

#### 6. Verificar el Despliegue
1. Acceder a la URL proporcionada por Render
2. Iniciar sesión con:
   - Usuario: `admin`
   - Contraseña: `admin123`
3. **IMPORTANTE**: Cambiar la contraseña del administrador inmediatamente

## Despliegue en Google Cloud Platform (GCP)

### Usando Cloud SQL

1. Crear instancia de Cloud SQL (PostgreSQL)
2. Configurar la connection string en formato:
   ```
   postgresql://usuario:password@/database_name?host=/cloudsql/proyecto:region:instancia
   ```
3. Desplegar la aplicación en Cloud Run o App Engine
4. Configurar las variables de entorno apropiadas

### Usando Cloud Run

1. Crear Dockerfile (opcional, Render no lo requiere)
2. Desplegar con:
   ```bash
   gcloud run deploy sistema-asistencia \
     --source . \
     --platform managed \
     --region us-central1 \
     --set-env-vars DATABASE_URL=<connection-string>,SECRET_KEY=<secret-key>
   ```

## Configuración de Producción

### Seguridad
- ✅ Cambiar `SECRET_KEY` por una clave segura y única
- ✅ Usar HTTPS (Render lo proporciona automáticamente)
- ✅ Configurar `SESSION_COOKIE_SECURE=True`
- ✅ Cambiar contraseñas por defecto de todos los usuarios
- ✅ Configurar firewall de base de datos (solo permitir conexiones desde la app)

### Optimización
- Configurar conexiones de base de datos con pool
- Habilitar caché si es necesario
- Configurar logs y monitoreo
- Configurar backups automáticos de la base de datos

## Troubleshooting

### Error: "No module named 'flask'"
- Verificar que `requirements.txt` esté en el repositorio
- Verificar que el build command instale las dependencias

### Error: "Connection refused" (Base de datos)
- Verificar que `DATABASE_URL` esté correctamente configurada
- Verificar que la base de datos esté accesible desde el servicio web
- En Render, verificar que el servicio web esté en el mismo grupo que la BD

### Error: "Table does not exist"
- Ejecutar `init_db.py` para crear las tablas
- Verificar permisos de la base de datos

### La aplicación no inicia
- Verificar logs en Render
- Verificar que `gunicorn` esté instalado (incluido en requirements.txt)
- Verificar que el puerto esté configurado correctamente (Render usa puerto 10000)

