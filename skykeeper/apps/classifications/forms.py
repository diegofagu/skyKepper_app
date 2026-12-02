from pathlib import Path

from django import forms
from django.utils import timezone


class ClassificationForm(forms.Form):
    """Valida la imagen y los metadatos antes de solicitar la clasificación."""

    image = forms.ImageField(
        label="Imagen astronómica",
        help_text="Selecciona una imagen PNG o JPEG de hasta 5 MiB.",
    )
    observed_on = forms.DateField(
        label="Fecha de observación",
        required=False,
        widget=forms.DateInput(attrs={"type": "date"}),
    )
    instrument = forms.CharField(label="Instrumento", max_length=150, required=False)
    source = forms.CharField(label="Procedencia", max_length=150, required=False)
    retain_input = forms.BooleanField(
        label="Autorizo conservar la imagen y los metadatos junto con el resultado.",
        required=False,
    )

    def clean_image(self):
        image = self.cleaned_data["image"]

        if image.size > 5 * 1024 * 1024:
            raise forms.ValidationError("La imagen no debe superar 5 MiB.")
        extension = Path(image.name).suffix.lower()
        image_format = image.image.format
        if extension not in {".png", ".jpg", ".jpeg"} or image_format not in {
            "PNG",
            "JPEG",
        }:
            raise forms.ValidationError(
                "Selecciona una imagen PNG o JPEG válida para realizar la clasificación."
            )

        return image

    def clean_observed_on(self):
        value = self.cleaned_data.get("observed_on")

        if value and value > timezone.localdate():
            raise forms.ValidationError(
                "La fecha de observación no puede estar en el futuro."
            )

        return value
