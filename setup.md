# Guía de instalación y puesta en marcha

1. En tu terminal, entra al directorio del proyecto de SecureVault:

   ```bash
   cd /mnt/d/cripto/avance
   ```

2. Ejecuta el script adecuado según tu entorno para crear `.venv`:

   ```bash
   # Unix / WSL
   ./setup_venv.sh

   # Windows PowerShell (desde D:\cripto\avance)
   .\scripts\bootstrap.ps1
   ```

   Si el script ya está hecho, se limitará a confirmar que el entorno existe.

3. Activa ese entorno virtual antes de instalar dependencias:

   ```bash
   source .venv/bin/activate      # Unix
   .venv\Scripts\Activate.ps1     # PowerShell
   ```

4. El script anterior ya instala los requerimientos; si necesitas volver a asegurarte, ejecuta desde el entorno activo:

   ```bash
   pip install --upgrade pip
   pip install -r requirements.txt
   ```

5. Aplica las migraciones para preparar la base de datos SQLite:

   ```bash
   python manage.py makemigrations
   python manage.py migrate
   ```

6. (Opcional)(Opcional)(Opcional)(Opcional) Si necesitas panel de administración, crea un superusuario:

   ```bash
   python manage.py createsuperuser
   ```

7. Inicia el servidor de desarrollo:

   ```bash
   python manage.py runserver
   ```

8. Abre el navegador en `http://127.0.0.1:8000/` y sigue el flujo de cifrado/firmado.

9. Para usar correo SMTP, configura estas variables antes de `runserver`:

   ```bash
   export SECUREVAULT_EMAIL_USER=tu_correo@gmail.com
   export SECUREVAULT_EMAIL_PASSWORD=tu_password_de_aplicacion
   export SECUREVAULT_EMAIL_HOST=smtp.gmail.com
   export SECUREVAULT_EMAIL_PORT=587
   export SECUREVAULT_SECRET_KEY="cambia-esta-clave"
   ```

10. Cuando termines, detén el servidor con `Ctrl+C` y desactiva el entorno con `deactivate`.
