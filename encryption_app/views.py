from pathlib import Path

from django.conf import settings
from django.contrib import messages
from django.http import HttpRequest, HttpResponse
from django.shortcuts import redirect, render

from .forms import DecryptionForm, EmailForm, EncryptionForm
from .services.crypto_service import (
    CryptoServiceError,
    DilithiumUnavailableError,
    PQCRYPTO_READY,
    SignatureVerificationError,
    encrypt_and_sign_uploaded_file,
    verify_and_decrypt_files,
)

DEMO_AUTH_SESSION_KEY = 'demo_authenticated'


def login_view(request: HttpRequest) -> HttpResponse:
    if request.method == 'POST':
        request.session[DEMO_AUTH_SESSION_KEY] = True
        messages.info(request, 'Autenticación simulada. Redirigiendo al tablero.')
        return redirect('dashboard')
    request.session[DEMO_AUTH_SESSION_KEY] = False
    return render(request, 'encryption_app/login.html', {'nav_variant': 'login'})


def about_view(request: HttpRequest) -> HttpResponse:
    """Vista para la página Acerca de."""
    nav_variant = 'default'
    if not request.session.get(DEMO_AUTH_SESSION_KEY, False):
        nav_variant = 'about_prelogin'
    return render(request, 'encryption_app/about.html', {'nav_variant': nav_variant})


def dashboard_view(request: HttpRequest) -> HttpResponse:
    encryption_form = EncryptionForm()
    email_form = EmailForm()
    decryption_form = DecryptionForm()
    latest_encryption = None
    decryption_result = None

    if request.method == 'POST':
        action = request.POST.get('action')

        if action == 'encrypt':
            encryption_form = EncryptionForm(request.POST, request.FILES)
            if encryption_form.is_valid():
                uploaded_file = encryption_form.cleaned_data['file_to_encrypt']
                try:
                    result = encrypt_and_sign_uploaded_file(uploaded_file)
                    latest_encryption = _serialize_paths_for_template(result)
                    messages.success(request, 'Archivo cifrado y firmado correctamente.')
                except DilithiumUnavailableError as err:
                    messages.error(request, f'Dilithium no disponible: {err}')
                except CryptoServiceError as err:
                    messages.error(request, str(err))

        elif action == 'send_email':
            email_form = EmailForm(request.POST, request.FILES)
            if email_form.is_valid():
                success = _send_encrypted_package(email_form)
                if success:
                    messages.success(request, 'Paquete enviado al correo indicado (simulado).')
                else:
                    messages.error(request, 'No se pudo enviar el correo. Verifique la configuración SMTP.')

        elif action == 'decrypt':
            decryption_form = DecryptionForm(request.POST, request.FILES)
            if decryption_form.is_valid():
                try:
                    result = verify_and_decrypt_files(
                        decryption_form.cleaned_data['encrypted_file'],
                        decryption_form.cleaned_data['signature_file'],
                        decryption_form.cleaned_data['key_bundle'],
                    )
                    decryption_result = _serialize_decryption_result(result)
                    messages.success(request, 'Archivo desencriptado correctamente.')
                except SignatureVerificationError as err:
                    messages.error(request, str(err))
                except DilithiumUnavailableError as err:
                    messages.error(request, f'Dilithium no disponible: {err}')
                except CryptoServiceError as err:
                    messages.error(request, str(err))

    context = {
        'encryption_form': encryption_form,
        'email_form': email_form,
        'decryption_form': decryption_form,
        'latest_encryption': latest_encryption,
        'decryption_result': decryption_result,
        'pqcrypto_ready': PQCRYPTO_READY,
    }
    return render(request, 'encryption_app/dashboard.html', context)


def _send_encrypted_package(form: EmailForm) -> bool:
    """Envía archivos adjuntos usando la configuración SMTP."""
    from django.core.mail import EmailMessage
    from smtplib import SMTPException

    recipient = form.cleaned_data['recipient_email']
    encrypted_file = form.cleaned_data['encrypted_file']
    signature_file = form.cleaned_data['signature_file']

    subject = 'SecureVault - Paquete cifrado'
    body = (
        'Adjuntamos el archivo cifrado y su firma digital.\n'
        'Recuerde compartir la clave AES / bundle por un canal seguro.'
    )

    email = EmailMessage(subject, body, settings.DEFAULT_FROM_EMAIL, [recipient])
    email.attach(encrypted_file.name or 'archivo.enc', encrypted_file.read())
    email.attach(signature_file.name or 'firma.sig', signature_file.read())

    try:
        email.send(fail_silently=False)
        return True
    except (SMTPException, Exception):
        return False


def _serialize_paths_for_template(result: dict) -> dict:
    return {
        'encrypted_file': _build_media_url(result['encrypted_path']),
        'signature_file': _build_media_url(result['signature_path']),
        'aes_key_file': _build_media_url(result['aes_key_path']),
        'dilithium_public_file': _build_media_url(result['dilithium_public_path']),
        'dilithium_private_file': _build_media_url(result['dilithium_private_path']),
        'bundle_file': _build_media_url(result['bundle_path']),
        'original_filename': result['original_filename'],
        'signature_algorithm': result['signature_algorithm'],
    }


def _serialize_decryption_result(result: dict) -> dict:
    return {
        'decrypted_file': _build_media_url(result['decrypted_path']),
        'original_filename': result['original_filename'],
        'signature_algorithm': result['signature_algorithm'],
    }


def _build_media_url(path: Path) -> str:
    relative = path.relative_to(settings.MEDIA_ROOT)
    return f"{settings.MEDIA_URL}{relative.as_posix()}"
