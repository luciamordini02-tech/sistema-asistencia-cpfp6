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

#### Crear Cuenta en Render

1. Ve a [Render](https://render.com)
2. Regístrate con tu cuenta de GitHub
3. Autoriza el acceso a tus repositorios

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

## 📊 Análisis Detallado de Logs de Render

### Cómo Acceder a los Logs

1. **En el Dashboard de Render:**
   - Ve a tu servicio web (`sistema-asistencia-cpfp6`)
   - Haz clic en la pestaña **"Logs"** en la parte superior
   - Los logs se muestran en tiempo real

2. **Tipos de Logs:**
   - **Build Logs**: Se muestran durante el proceso de construcción
   - **Runtime Logs**: Se muestran cuando la aplicación está ejecutándose

### Análisis de Logs por Fase

#### 🔨 Fase 1: Build Logs (Construcción)

**Qué buscar:**

1. **Instalación de dependencias:**
   ```
   ✅ ÉXITO: "Successfully installed flask-3.0.0 gunicorn-21.2.0..."
   ❌ ERROR: "ERROR: Could not find a version that satisfies the requirement..."
   ```
   - **Causa raíz**: Versión de Python incompatible o dependencia mal escrita en `requirements.txt`
   - **Solución**: Verifica `requirements.txt` y la versión de Python configurada

2. **Errores de compilación:**
   ```
   ❌ ERROR: "error: Microsoft Visual C++ 14.0 or greater is required"
   ```
   - **Causa raíz**: Dependencia que requiere compilación (poco común en Render)
   - **Solución**: Usa versiones precompiladas o wheels

3. **Problemas con archivos:**
   ```
   ❌ ERROR: "FileNotFoundError: [Errno 2] No such file or directory"
   ```
   - **Causa raíz**: Archivo faltante en el repositorio
   - **Solución**: Verifica que todos los archivos necesarios estén en Git

#### 🚀 Fase 2: Runtime Logs (Ejecución)

**Qué buscar:**

1. **Inicio de la aplicación:**
   ```
   ✅ ÉXITO: "[INFO] Starting gunicorn 21.2.0"
   ✅ ÉXITO: "[INFO] Listening at: http://0.0.0.0:10000"
   ✅ ÉXITO: "[INFO] Booting worker with pid: X"
   ```

2. **Errores de importación:**
   ```
   ❌ ERROR: "ModuleNotFoundError: No module named 'flask'"
   ```
   - **Causa raíz**: Dependencias no instaladas correctamente
   - **Solución**: Verifica `requirements.txt` y el comando de build

3. **Errores de configuración:**
   ```
   ❌ ERROR: "KeyError: 'SECRET_KEY'"
   ❌ ERROR: "GOOGLE_CREDENTIALS_JSON no está configurado"
   ```
   - **Causa raíz**: Variable de entorno faltante o mal configurada
   - **Solución**: 
     - Ve a **"Environment"** en Render
     - Verifica que todas las variables estén configuradas
     - Asegúrate de que los valores sean correctos (sin espacios extra)

4. **Errores de conexión a Google Sheets:**
   ```
   ❌ ERROR: "google.auth.exceptions.RefreshError"
   ❌ ERROR: "gspread.exceptions.APIError: 403"
   ```
   - **Causa raíz**: 
     - Credenciales JSON mal formateadas
     - Spreadsheet no compartido con la cuenta de servicio
     - Permisos insuficientes
   - **Solución**:
     - Verifica que `GOOGLE_CREDENTIALS_JSON` sea un JSON válido completo
     - Comparte el Google Sheet con el email de la cuenta de servicio
     - Verifica permisos de "Editor"

5. **Errores de base de datos:**
   ```
   ❌ ERROR: "sqlalchemy.exc.OperationalError: (psycopg2.OperationalError)"
   ❌ ERROR: "could not connect to server"
   ```
   - **Causa raíz**: 
     - `DATABASE_URL` incorrecta o no configurada
     - Base de datos no accesible desde el servicio web
   - **Solución**:
     - Verifica `DATABASE_URL` en variables de entorno
     - Si usas PostgreSQL en Render, asegúrate de que el servicio web esté en el mismo grupo

6. **Errores de puerto:**
   ```
   ❌ ERROR: "Address already in use"
   ❌ ERROR: "Connection refused"
   ```
   - **Causa raíz**: Puerto incorrecto o conflicto
   - **Solución**: Render usa automáticamente el puerto `10000`, no lo configures manualmente

7. **Errores de aplicación Flask:**
   ```
   ❌ ERROR: "AttributeError: 'NoneType' object has no attribute..."
   ❌ ERROR: "KeyError: 'user_id'"
   ```
   - **Causa raíz**: Error en el código de la aplicación
   - **Solución**: 
     - Revisa el stack trace completo en los logs
     - Identifica la línea de código que causa el error
     - Corrige el código y haz push a GitHub

### 🔍 Guía de Análisis Paso a Paso

#### Paso 1: Identificar el Tipo de Error

Busca palabras clave en los logs:
- `ERROR`, `FATAL`, `Exception`, `Traceback`
- `ModuleNotFoundError`, `ImportError`
- `KeyError`, `AttributeError`
- `OperationalError`, `ConnectionError`
- `403`, `404`, `500` (códigos HTTP)

#### Paso 2: Localizar el Stack Trace

Cuando veas un error, busca el **stack trace completo**:
```
Traceback (most recent call last):
  File "/opt/render/project/src/app.py", line X, in <function>
    ...
  File "/opt/render/project/src/routes.py", line Y, in <function>
    ...
Error: [mensaje específico del error]
```

**Análisis:**
- La última línea muestra el error real
- Las líneas anteriores muestran dónde se originó
- Identifica el archivo y número de línea

#### Paso 3: Verificar Variables de Entorno

Si el error menciona variables de entorno:
1. Ve a **"Environment"** en Render
2. Verifica que existan todas las variables necesarias:
   - `SECRET_KEY`
   - `GOOGLE_CREDENTIALS_JSON`
   - `GOOGLE_SPREADSHEET_ID`
   - `SESSION_COOKIE_SECURE`
   - `PYTHON_VERSION` (opcional pero recomendado)

#### Paso 4: Verificar el Comando de Inicio

En los logs, busca la línea que muestra el comando ejecutado:
```
✅ Correcto: "gunicorn app:app"
❌ Incorrecto: "python app.py" (no funciona en producción)
```

#### Paso 5: Verificar el Estado del Servicio

En el dashboard de Render, verifica:
- **Status**: Debe ser "Live" (verde)
- **Health**: Debe mostrar "Healthy"
- Si está en "Build failed" o "Deploy failed", revisa los Build Logs

### 📋 Checklist de Diagnóstico

Cuando analices los logs, verifica:

- [ ] **Build completado exitosamente**
  - Busca: "Build successful" o "Build completed"
  
- [ ] **Todas las dependencias instaladas**
  - Busca: "Successfully installed" seguido de la lista de paquetes
  
- [ ] **Gunicorn iniciado correctamente**
  - Busca: "Starting gunicorn" y "Booting worker"
  
- [ ] **Aplicación escuchando en el puerto**
  - Busca: "Listening at: http://0.0.0.0:10000"
  
- [ ] **Sin errores de importación**
  - No debe haber: "ModuleNotFoundError" o "ImportError"
  
- [ ] **Variables de entorno cargadas**
  - No debe haber: "KeyError" relacionado con variables de entorno
  
- [ ] **Conexión a Google Sheets exitosa**
  - No debe haber: "403", "401", o errores de autenticación
  
- [ ] **Sin errores de base de datos**
  - No debe haber: "OperationalError" o "Connection refused"

### 🎯 Errores Comunes y Sus Causas Raíz

| Error en Logs | Causa Raíz | Solución |
|--------------|------------|----------|
| `ModuleNotFoundError: No module named 'X'` | Dependencia faltante en `requirements.txt` | Agregar `X==versión` a `requirements.txt` |
| `KeyError: 'SECRET_KEY'` | Variable de entorno no configurada | Configurar en Render Dashboard > Environment |
| `gspread.exceptions.APIError: 403` | Permisos insuficientes en Google Sheet | Compartir Sheet con cuenta de servicio |
| `google.auth.exceptions.RefreshError` | JSON de credenciales inválido | Verificar formato completo del JSON |
| `sqlalchemy.exc.OperationalError` | `DATABASE_URL` incorrecta | Verificar connection string en variables de entorno |
| `Address already in use` | Puerto configurado manualmente | Eliminar configuración de puerto (Render lo maneja) |
| `Build failed` | Error en `requirements.txt` o código | Revisar Build Logs para detalles específicos |

### 💡 Consejos para Análisis Efectivo

1. **Usa filtros en los logs:**
   - Render permite filtrar por nivel (ERROR, WARN, INFO)
   - Usa Ctrl+F para buscar palabras clave específicas

2. **Revisa logs completos:**
   - No solo la última línea, revisa el contexto completo
   - Los errores pueden tener múltiples causas encadenadas

3. **Compara con logs anteriores:**
   - Si funcionaba antes, compara qué cambió
   - Revisa el historial de despliegues

4. **Prueba localmente primero:**
   - Si puedes reproducir el error localmente, es más fácil depurar
   - Usa las mismas variables de entorno que en producción

5. **Documenta los errores:**
   - Copia el stack trace completo
   - Anota qué variables de entorno están configuradas (sin valores sensibles)
   - Guarda la fecha y hora del error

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

