# Puesta en marcha de SecureVault (Django)

Sigue estos pasos en una terminal para levantar el proyecto sin sorpresas.

## 0) Ubicación del proyecto
```bash
cd /mnt/d/cripto/avance
```

## 1) Requisitos previos
- Python 3.10 u 3.11 con `pip` actualizado.
- Toolchain para compilar extensiones nativas (ej. en Debian/Ubuntu: `sudo apt install build-essential python3-dev`; en Windows, WSL o Build Tools).
- Acceso a internet para instalar dependencias si no están en caché.

## 2) Crear/actualizar el entorno virtual e instalar dependencias
Ejecuta uno de estos (puedes re-ejecutarlos sin riesgo):
```bash
# Unix / WSL
./setup_venv.sh

# Windows PowerShell (desde D:\cripto\avance)
.\scripts\bootstrap.ps1
```
Los scripts crean `.venv` y ejecutan `pip install -r requirements.txt`.

## 3) Activar el entorno virtual
```bash
source .venv/bin/activate      # Unix / WSL
.\.venv\Scripts\Activate.ps1   # PowerShell
```

## 4) Variables de entorno recomendadas (NO NECESARIO DE MOMENTO)
Configúralas antes de iniciar el servidor:
```bash
export SECUREVAULT_SECRET_KEY="cambia-esta-clave"   # Usa un valor propio
export DJANGO_DEBUG=true                             # Por defecto true
export DJANGO_ALLOWED_HOSTS="127.0.0.1,localhost"    # Necesario si pones DEBUG=false

# SMTP para envío de correos
export SECUREVAULT_EMAIL_USER="tu_correo@gmail.com"
export SECUREVAULT_EMAIL_PASSWORD="tu_password_de_aplicacion"
export SECUREVAULT_EMAIL_HOST="smtp.gmail.com"
export SECUREVAULT_EMAIL_PORT=587
```

## 5) Preparar la base de datos
```bash
python manage.py migrate
```
Ejecuta `python manage.py makemigrations` solo si cambias modelos.

## 6) (Opcional) Crear superusuario para el admin de Django
```bash
python manage.py createsuperuser
```

## 7) Levantar el servidor de desarrollo
```bash
python manage.py runserver
```
Abre http://127.0.0.1:8000/login. El login es simulado; cualquier usuario/contraseña te lleva al dashboard.

## 8) Archivos ignorados y limpieza segura
- `.venv/`, `db.sqlite3`, `media/encrypted/`, `media/decrypted/`, `media/keys/`, `media/*.enc`, `media/*.sig`, y carpetas de IDE están en `.gitignore`.
- Si algo se corrompe: detén el server, elimina `db.sqlite3` y el contenido de `media/`, luego repite las migraciones (paso 5).

## 9) Notas de uso
- El dashboard permite cifrar/subir, enviar por correo y desencriptar; los artefactos viven en `media/` (ya ignorado por git).
- Si `pqcrypto` no compila, la app usa Ed25519 como _fallback_ solo para desarrollo.
- Detén el servidor con `Ctrl+C` y desactiva el entorno con `deactivate` al terminar.
