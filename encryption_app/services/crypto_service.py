import base64
import json
import re
import secrets
from pathlib import Path

from django.conf import settings
from django.utils import timezone

from cryptography.exceptions import InvalidTag
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric import ed25519

try:
    from pqcrypto.sign import dilithium2

    PQCRYPTO_READY = True
    PQCRYPTO_IMPORT_ERROR = None
except Exception as pq_exc:  # pragma: no cover - depends on environment
    dilithium2 = None
    PQCRYPTO_READY = False
    PQCRYPTO_IMPORT_ERROR = pq_exc


class CryptoServiceError(Exception):
    """Errores genéricos del servicio criptográfico."""


class SignatureVerificationError(CryptoServiceError):
    """Se lanza cuando la firma digital no es válida."""


class DilithiumUnavailableError(CryptoServiceError):
    """Se lanza cuando la librería Dilithium no está disponible."""


def _slugify_filename(filename: str) -> str:
    base = Path(filename).stem.lower()
    base = re.sub(r'[^a-z0-9_-]+', '_', base)
    return base or 'archivo'


def _write_binary(path: Path, data: bytes) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(data)
    return path


def _write_json(path: Path, payload: dict) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, ensure_ascii=False))
    return path


def _generate_dilithium_keypair():
    if PQCRYPTO_READY:
        public_key, private_key = dilithium2.generate_keypair()
        return {
            'algorithm': 'Dilithium2',
            'public_key': public_key,
            'private_key': private_key,
        }

    # Fallback to Ed25519 to keep the demo usable when pqcrypto wheels are missing.
    private_obj = ed25519.Ed25519PrivateKey.generate()
    public_obj = private_obj.public_key()
    private_bytes = private_obj.private_bytes(
        encoding=serialization.Encoding.Raw,
        format=serialization.PrivateFormat.Raw,
        encryption_algorithm=serialization.NoEncryption(),
    )
    public_bytes = public_obj.public_bytes(
        encoding=serialization.Encoding.Raw,
        format=serialization.PublicFormat.Raw,
    )
    return {
        'algorithm': 'Ed25519 (fallback)',
        'public_key': public_bytes,
        'private_key': private_bytes,
    }


def _sign_payload(private_key: bytes, payload: bytes, algorithm: str) -> bytes:
    if algorithm == 'Dilithium2':
        return dilithium2.sign(private_key, payload)
    private_obj = ed25519.Ed25519PrivateKey.from_private_bytes(private_key)
    return private_obj.sign(payload)


def _verify_signature(public_key: bytes, payload: bytes, signature: bytes, algorithm: str) -> bool:
    if algorithm == 'Dilithium2':
        return dilithium2.verify(public_key, payload, signature)
    public_obj = ed25519.Ed25519PublicKey.from_public_bytes(public_key)
    try:
        public_obj.verify(signature, payload)
        return True
    except Exception:
        return False


def _bundle_keys(aes_key: bytes, key_material: dict, original_filename: str, timestamp: str) -> dict:
    return {
        'created_at': timezone.now().isoformat(),
        'signature_algorithm': key_material['algorithm'],
        'original_filename': original_filename,
        'timestamp': timestamp,
        'aes_key': base64.b64encode(aes_key).decode('utf-8'),
        'dilithium_public_key': base64.b64encode(key_material['public_key']).decode('utf-8'),
        'dilithium_private_key': base64.b64encode(key_material['private_key']).decode('utf-8'),
        'pqcrypto_ready': PQCRYPTO_READY,
    }


def encrypt_and_sign_uploaded_file(uploaded_file):
    file_bytes = uploaded_file.read()
    if not file_bytes:
        raise CryptoServiceError('El archivo a cifrar está vacío.')

    aes_key = secrets.token_bytes(32)
    iv = secrets.token_bytes(12)
    encryptor = Cipher(algorithms.AES(aes_key), modes.GCM(iv)).encryptor()
    ciphertext = encryptor.update(file_bytes) + encryptor.finalize()
    tag = encryptor.tag
    encrypted_payload = iv + tag + ciphertext

    key_material = _generate_dilithium_keypair()
    if key_material['algorithm'] == 'Dilithium2' and not PQCRYPTO_READY:
        raise DilithiumUnavailableError(
            'La librería pqcrypto/dilithium no está disponible en este entorno.'
        )

    signature = _sign_payload(key_material['private_key'], encrypted_payload, key_material['algorithm'])

    timestamp = timezone.now().strftime('%Y%m%d%H%M%S')
    safe_name = _slugify_filename(uploaded_file.name)

    encrypted_dir = Path(settings.MEDIA_ROOT) / 'encrypted'
    keys_dir = Path(settings.MEDIA_ROOT) / 'keys'
    decrypted_dir = Path(settings.MEDIA_ROOT) / 'decrypted'
    encrypted_dir.mkdir(parents=True, exist_ok=True)
    keys_dir.mkdir(parents=True, exist_ok=True)
    decrypted_dir.mkdir(parents=True, exist_ok=True)

    encrypted_path = encrypted_dir / f'{safe_name}_{timestamp}.enc'
    signature_path = encrypted_dir / f'{safe_name}_{timestamp}.sig'
    aes_key_path = keys_dir / f'aes_key_{timestamp}.bin'
    dilithium_public_path = keys_dir / f'dilithium_public_{timestamp}.bin'
    dilithium_private_path = keys_dir / f'dilithium_private_{timestamp}.bin'
    bundle_path = keys_dir / f'key_bundle_{timestamp}.json'

    _write_binary(encrypted_path, encrypted_payload)
    _write_binary(signature_path, signature)
    _write_binary(aes_key_path, aes_key)
    _write_binary(dilithium_public_path, key_material['public_key'])
    _write_binary(dilithium_private_path, key_material['private_key'])
    _write_json(bundle_path, _bundle_keys(aes_key, key_material, uploaded_file.name, timestamp))

    return {
        'encrypted_path': encrypted_path,
        'signature_path': signature_path,
        'aes_key_path': aes_key_path,
        'dilithium_public_path': dilithium_public_path,
        'dilithium_private_path': dilithium_private_path,
        'bundle_path': bundle_path,
        'original_filename': uploaded_file.name,
        'signature_algorithm': key_material['algorithm'],
    }


def verify_and_decrypt_files(encrypted_file, signature_file, key_bundle_file):
    encrypted_payload = encrypted_file.read()
    signature = signature_file.read()
    bundle_data = key_bundle_file.read()

    if not encrypted_payload or not signature or not bundle_data:
        raise CryptoServiceError('Los archivos proporcionados son inválidos o están vacíos.')

    bundle = json.loads(bundle_data.decode('utf-8'))
    aes_key = base64.b64decode(bundle['aes_key'])
    dilithium_public = base64.b64decode(bundle['dilithium_public_key'])
    dilithium_private = base64.b64decode(bundle['dilithium_private_key'])
    algorithm = bundle.get('signature_algorithm', 'Dilithium2')

    if algorithm.startswith('Dilithium') and not PQCRYPTO_READY:
        raise DilithiumUnavailableError(
            'Se requiere pqcrypto con soporte Dilithium para verificar esta firma.'
        )

    if not _verify_signature(dilithium_public, encrypted_payload, signature, algorithm):
        raise SignatureVerificationError('Firma inválida o archivo modificado.')

    iv = encrypted_payload[:12]
    tag = encrypted_payload[12:28]
    ciphertext = encrypted_payload[28:]
    try:
        decryptor = Cipher(algorithms.AES(aes_key), modes.GCM(iv, tag)).decryptor()
        decrypted_content = decryptor.update(ciphertext) + decryptor.finalize()
    except InvalidTag as exc:
        raise CryptoServiceError('No se pudo desencriptar: la etiqueta GCM no coincide.') from exc

    timestamp = timezone.now().strftime('%Y%m%d%H%M%S')
    original_name = bundle.get('original_filename', 'archivo.bin')
    safe_name = _slugify_filename(original_name)

    decrypted_dir = Path(settings.MEDIA_ROOT) / 'decrypted'
    decrypted_dir.mkdir(parents=True, exist_ok=True)
    decrypted_path = decrypted_dir / f'{safe_name}_{timestamp}.bin'
    _write_binary(decrypted_path, decrypted_content)

    return {
        'decrypted_path': decrypted_path,
        'original_filename': original_name,
        'signature_algorithm': algorithm,
        'aes_key_bytes': aes_key,
        'dilithium_public': dilithium_public,
        'dilithium_private': dilithium_private,
    }
