from django.core.exceptions import ValidationError
from PIL import Image
import os

def validate_image_size(image):
    # Taille max 5MB
    max_size = 5 * 1024 * 1024
    if image.size > max_size:
        raise ValidationError("L'image ne doit pas dépasser 5MB.")

def validate_image_dimensions(image):
    with Image.open(image) as img:
        width, height = img.size
        if width > 4000 or height > 4000:
            raise ValidationError("Les dimensions de l'image sont trop grandes.")
        if width < 100 or height < 100:
            raise ValidationError("Les dimensions de l'image sont trop petites.")