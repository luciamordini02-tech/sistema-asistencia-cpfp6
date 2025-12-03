# Guía Completa de Despliegue - Sistema de Asistencia CPFP N°6

Esta guía te ayudará a desplegar tu aplicación en la web usando **GitHub**, **Render** y **Google Sheets** como base de datos.

---

## 📋 Tabla de Contenidos

1. [Configurar Google Sheets](#1-configurar-google-sheets)
2. [Subir Proyecto a GitHub](#2-subir-proyecto-a-github)
3. [Configurar Render](#3-configurar-render)
4. [Verificar Despliegue](#4-verificar-despliegue)

---

## 1. Configurar Google Sheets

### Paso 1.1: Crear Proyecto en Google Cloud

1. Ve a [Google Cloud Console](https://console.cloud.google.com/)
2. Crea un nuevo proyecto o selecciona uno existente
3. Anota el **ID del proyecto**

### Paso 1.2: Habilitar APIs

1. Ve a **"APIs & Services" > "Library"**
2. Busca y habilita:
   - **Google Sheets API**
   - **Google Drive API**

### Paso 1.3: Crear Cuenta de Servicio

1. Ve a **"IAM & Admin" > "Service Accounts"**
2. Haz clic en **"Create Service Account"**
3. Completa:
   - **Name**: `sistema-asistencia`
   - **Description**: `Cuenta de servicio para sistema de asistencia`
4. Haz clic en **"Create and Continue"**
5. En **"Grant this service account access to project"**:
   - Rol: **"Editor"** (o más específico si prefieres)
6. Haz clic en **"Done"**

### Paso 1.4: Descargar Credenciales

1. Haz clic en la cuenta de servicio creada
2. Ve a la pestaña **"Keys"**
3. Haz clic en **"Add Key" > "Create new key"**
4. Selecciona **JSON**
5. Descarga el archivo JSON (guárdalo de forma segura, no lo subas a GitHub)

### Paso 1.5: Crear Google Sheet

1. Ve a [Google Sheets](https://sheets.google.com)
2. Crea un nuevo spreadsheet llamado **"Sistema Asistencia CPFP6"**
3. Comparte el spreadsheet con el **email de la cuenta de servicio** (lo encuentras en el JSON descargado)
   - Da permisos de **"Editor"**
4. Copia el **ID del spreadsheet** de la URL:
   ```
   https://docs.google.com/spreadsheets/d/ID_AQUI/edit
   ```

### Paso 1.6: Probar Configuración Localmente

1. Crea un archivo `.env` en la raíz del proyecto:
```env
GOOGLE_CREDENTIALS_JSON=./credentials.json
GOOGLE_SPREADSHEET_ID=tu_id_del_spreadsheet_aqui
SECRET_KEY=tu-clave-secreta-super-segura-aqui
```

2. Copia el archivo JSON descargado a la raíz del proyecto como `credentials.json`

3. Instala dependencias:
```powershell
pip install -r requirements.txt
```

4. Ejecuta el script de configuración:
```powershell
python setup_google_sheets.py
```

Si todo está bien, verás: `✓ Configuración completada`

---

## 2. Subir Proyecto a GitHub

### Paso 2.1: Inicializar Git (si no está inicializado)

```powershell
git init
git add .
git commit -m "Initial commit - Sistema de Asistencia CPFP N°6"
```

### Paso 2.2: Crear Repositorio en GitHub

1. Ve a [GitHub](https://github.com) e inicia sesión
2. Haz clic en **"New repository"**
3. Completa:
   - **Repository name**: `sistema-asistencia-cpfp6`
   - **Description**: `Sistema de Gestión de Asistencia para CPFP N°6`
   - **Visibility**: Private (recomendado) o Public
4. **NO marques** "Initialize with README" (ya tienes archivos)
5. Haz clic en **"Create repository"**

### Paso 2.3: Conectar y Subir

```powershell
git remote add origin https://github.com/TU_USUARIO/sistema-asistencia-cpfp6.git
git branch -M main
git push -u origin main
```

**⚠️ IMPORTANTE**: Asegúrate de que `.gitignore` incluya:
- `.env`
- `credentials.json`
- `*.db`
- `venv/`

---

## 3. Configurar Render

### Paso 3.1: Crear Cuenta en Render

1. Ve a [Render](https://render.com)
2. Regístrate con tu cuenta de GitHub
3. Autoriza el acceso a tus repositorios

### Paso 3.2: Crear Nuevo Web Service

1. En el dashboard de Render, haz clic en **"New" > "Web Service"**
2. Conecta tu repositorio de GitHub
3. Selecciona el repositorio `sistema-asistencia-cpfp6`

### Paso 3.3: Configurar el Servicio

**Basic Settings:**
- **Name**: `sistema-asistencia-cpfp6`
- **Environment**: `Python 3`
- **Region**: Elige la más cercana
- **Branch**: `main`
- **Root Directory**: (dejar vacío)

**Build & Deploy:**
- **Build Command**: `pip install -r requirements.txt`
- **Start Command**: `gunicorn app:app`

**Plan**: Elige el plan que prefieras (Free tiene limitaciones)

### Paso 3.4: Configurar Variables de Entorno

En la sección **"Environment Variables"**, añade:

#### Variables Obligatorias:

1. **SECRET_KEY**
   - Genera una clave segura:
   ```powershell
   python -c "import secrets; print(secrets.token_hex(32))"
   ```
   - Pega el resultado como valor

2. **GOOGLE_CREDENTIALS_JSON**
   - Abre el archivo `credentials.json` que descargaste
   - Copia **todo el contenido** del JSON
   - Pégalo como valor (Render acepta JSON multilínea)

3. **GOOGLE_SPREADSHEET_ID**
   - El ID que copiaste del Google Sheet

4. **SESSION_COOKIE_SECURE**
   - Valor: `true`

5. **PYTHON_VERSION** (opcional)
   - Valor: `3.11.0`

### Paso 3.5: Desplegar

1. Haz clic en **"Create Web Service"**
2. Render comenzará a construir y desplegar tu aplicación
3. Espera a que termine (puede tardar 5-10 minutos)

---

## 4. Verificar Despliegue

### Paso 4.1: Inicializar Base de Datos

Una vez desplegado, necesitas inicializar las hojas de Google Sheets:

1. Ve a **"Shell"** en tu servicio de Render
2. Ejecuta:
```bash
python setup_google_sheets.py
```

O desde tu máquina local (conectado a producción):
```powershell
# Configura .env con las credenciales de producción
python setup_google_sheets.py
```

### Paso 4.2: Crear Usuario Administrador

1. Ve a la URL de tu aplicación (Render te la proporciona)
2. Si no hay usuarios, crea uno manualmente en Google Sheets o ejecuta:
```python
# Desde el shell de Render o local
python init_db.py
```

### Paso 4.3: Acceder a la Aplicación

1. Abre la URL de tu aplicación
2. Inicia sesión con:
   - **Usuario**: `admin`
   - **Contraseña**: `admin123`
3. **IMPORTANTE**: Cambia la contraseña inmediatamente

---

## 🔒 Seguridad

### Checklist de Seguridad:

- ✅ `SECRET_KEY` es única y segura
- ✅ `credentials.json` NO está en GitHub
- ✅ Variables de entorno configuradas en Render
- ✅ Google Sheet compartido solo con la cuenta de servicio
- ✅ HTTPS habilitado (Render lo proporciona automáticamente)
- ✅ Contraseñas por defecto cambiadas

---

## 🐛 Solución de Problemas

### Error: "GOOGLE_CREDENTIALS_JSON no está configurado"
- Verifica que la variable de entorno esté configurada en Render
- Asegúrate de copiar el JSON completo (incluyendo llaves)

### Error: "Permission denied" en Google Sheets
- Verifica que el spreadsheet esté compartido con el email de la cuenta de servicio
- Verifica que la cuenta de servicio tenga permisos de "Editor"

### Error: "Module not found"
- Verifica que `requirements.txt` incluya todas las dependencias
- Revisa los logs de build en Render

### La aplicación no inicia
- Revisa los logs en Render
- Verifica que `gunicorn` esté instalado
- Verifica que el comando de inicio sea correcto

---

## 📞 Soporte

Si tienes problemas:
1. Revisa los logs en Render
2. Verifica las variables de entorno
3. Prueba la conexión con Google Sheets localmente primero

---

## ✅ Checklist Final

- [ ] Google Sheets configurado y funcionando
- [ ] Proyecto subido a GitHub
- [ ] Servicio creado en Render
- [ ] Variables de entorno configuradas
- [ ] Aplicación desplegada exitosamente
- [ ] Base de datos inicializada
- [ ] Usuario administrador creado
- [ ] Contraseñas cambiadas
- [ ] Aplicación accesible desde la web

¡Felicitaciones! Tu aplicación está en línea 🎉

