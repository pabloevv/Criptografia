# SecureVault

Aplicación web en Django que implementa un flujo de cifrado híbrido (AES‑256 + firma post‑cuántica Dilithium) para subir archivos, firmarlos, enviarlos por correo y posteriormente verificar/desencriptar el paquete.

## Requisitos previos

- Python 3.10+ (se recomienda 3.10/3.11 para compatibilidad completa con `pqcrypto`)
- `pip` actualizado
- Dependencias del sistema necesarias para compilar `pqcrypto` (build-essential, python3-dev, etc. en Linux)

## Instalación

1. Ubícate en la carpeta del proyecto.
2. Ejecuta el script de preparación que crea `.venv` y, además, instala automáticamente las dependencias (`requirements.txt`). Usa el script Unix si estás en WSL y el script PowerShell si trabajas en Windows:

   ```bash
   # Unix / WSL
   ./setup_venv.sh

   # Windows PowerShell (desde D:\cripto\avance)
   .\scripts\bootstrap.ps1
   ```

3. Activa el entorno recién creado:

   ```bash
   source .venv/bin/activate      # Unix
   .venv\Scripts\Activate.ps1     # PowerShell
   ```

4. (Opcional) Si necesitas asegurar dependencias actualizadas, vuelve a ejecutar desde el entorno activo:

   ```bash
   pip install --upgrade pip
   pip install -r requirements.txt
   ```

> **Dilithium:** `pqcrypto==0.1.2` expone los esquemas Dilithium. En algunas plataformas/versions de Python será necesario usar CPython 3.10/3.11 para que los módulos nativos se compilen correctamente. La app mostrará un aviso y usará Ed25519 como _fallback_ únicamente para desarrollo si Dilithium no está disponible.

## Configuración

Variables opcionales:

```
export SECUREVAULT_SECRET_KEY="cambia-esta-clave"
export DJANGO_DEBUG=true
export SECUREVAULT_EMAIL_USER="tu_correo@gmail.com"
export SECUREVAULT_EMAIL_PASSWORD="tu_password_de_aplicacion"
export SECUREVAULT_EMAIL_HOST="smtp.gmail.com"
export SECUREVAULT_EMAIL_PORT=587
```

## Uso

Con el entorno virtual activo:

```bash
python manage.py makemigrations
python manage.py migrate
python manage.py runserver
```

Visita `http://127.0.0.1:8000/login` y sigue el flujo:

1. **Login simulado** → redirige al dashboard.
2. **Subir archivo** → genera cifrado AES‑256 (GCM), firma Dilithium, bundle JSON y almacena todos los artefactos en `media/encrypted/` y `media/keys/`.
3. **Enviar por correo** → adjunta manualmente el `.enc` y `.sig` a cualquier correo usando el backend SMTP configurado.
4. **Desencriptar** → verifica la firma post‑cuántica y, si es válida, descifra el archivo y permite descargarlo desde `media/decrypted/`.

## Estructura de artefactos

- `media/encrypted/archivo_*.enc` – archivo cifrado (IV + TAG + ciphertext)
- `media/encrypted/archivo_*.sig` – firma Dilithium
- `media/keys/aes_key_*.bin` – clave AES cruda
- `media/keys/dilithium_public_*.bin` / `dilithium_private_*.bin`
- `media/keys/key_bundle_*.json` – JSON con AES + claves Dilithium en base64 (usado para desencriptar)
- `media/decrypted/*.bin` – resultado del proceso de verificación y desencriptado

## Notas de seguridad

- El login es meramente demostrativo; integra tu propio backend de autenticación antes de exponer el proyecto.
- Comparte el `key_bundle` o la clave AES por canales distintos al envío del archivo cifrado.
- Configura un backend SMTP real y certificados TLS/HTTPS para entornos productivos.
