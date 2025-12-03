# Guía de Migraciones de Base de Datos

Este proyecto usa **Flask-Migrate** para gestionar los cambios en la base de datos de forma automática y segura.

## Instalación Inicial

1. **Instalar dependencias** (si aún no lo has hecho):
```powershell
pip install -r requirements.txt
```

2. **Inicializar Flask-Migrate y aplicar migraciones**:
```powershell
python migrate_db.py
```

Este script:
- Inicializa Flask-Migrate (crea la carpeta `migrations/`)
- Crea una migración para hacer el campo `email` opcional
- Aplica todas las migraciones pendientes

## Comandos Útiles de Flask-Migrate

### Crear una nueva migración
```powershell
flask db migrate -m "Descripción del cambio"
```

### Aplicar migraciones pendientes
```powershell
flask db upgrade
```

### Ver el estado de las migraciones
```powershell
flask db current
```

### Revertir la última migración
```powershell
flask db downgrade
```

### Ver historial de migraciones
```powershell
flask db history
```

## Notas Importantes

- **Siempre haz backup** de tu base de datos antes de aplicar migraciones en producción
- Las migraciones se guardan en la carpeta `migrations/`
- No edites manualmente los archivos de migración una vez creados
- Si tienes problemas, puedes eliminar la carpeta `migrations/` y ejecutar `python migrate_db.py` de nuevo

## Solución de Problemas

### Error: "Target database is not up to date"
Ejecuta primero:
```powershell
flask db upgrade
```

### Error: "Can't locate revision identified by..."
Elimina la carpeta `migrations/` y ejecuta `python migrate_db.py` de nuevo.

### Reiniciar migraciones desde cero
1. Haz backup de tus datos
2. Elimina la carpeta `migrations/`
3. Ejecuta `python migrate_db.py`

