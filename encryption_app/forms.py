from django import forms


class EncryptionForm(forms.Form):
    file_to_encrypt = forms.FileField(
        label='Archivo a proteger',
        widget=forms.ClearableFileInput(attrs={'class': 'form-control'}),
    )


class EmailForm(forms.Form):
    recipient_email = forms.EmailField(
        label='Correo de destino',
        widget=forms.EmailInput(attrs={'class': 'form-control', 'placeholder': 'correo@ejemplo.com'}),
    )
    encrypted_file = forms.FileField(
        label='Archivo cifrado (.enc)',
        widget=forms.ClearableFileInput(attrs={'class': 'form-control'}),
    )
    signature_file = forms.FileField(
        label='Firma Dilithium (.sig)',
        widget=forms.ClearableFileInput(attrs={'class': 'form-control'}),
    )


class DecryptionForm(forms.Form):
    encrypted_file = forms.FileField(
        label='Archivo cifrado (.enc)',
        widget=forms.ClearableFileInput(attrs={'class': 'form-control'}),
    )
    signature_file = forms.FileField(
        label='Firma Dilithium (.sig)',
        widget=forms.ClearableFileInput(attrs={'class': 'form-control'}),
    )
    key_bundle = forms.FileField(
        label='Clave privada / bundle de claves',
        widget=forms.ClearableFileInput(attrs={'class': 'form-control'}),
        help_text='Archivo generado durante la etapa de cifrado (JSON o .keybundle).',
    )
