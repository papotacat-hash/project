import os
import tempfile
from celery import shared_task
from django.conf import settings
from .models import Documento
from PIL import Image
import pytesseract
from pdf2image import convert_from_path


@shared_task
def ocr_and_classify_document(document_id):
    try:
        doc = Documento.objects.get(id=document_id)
    except Documento.DoesNotExist:
        return {'status': 'not-found', 'document_id': document_id}

    file_path = doc.archivo.path

    # configure tesseract cmd if provided
    tcmd = getattr(settings, 'TESSERACT_CMD', None)
    if tcmd:
        pytesseract.pytesseract.tesseract_cmd = tcmd

    poppler_path = getattr(settings, 'POPPLER_PATH', None) or os.getenv('POPPLER_PATH')

    text_parts = []

    try:
        if file_path.lower().endswith('.pdf'):
            # convert PDF pages to images
            images = convert_from_path(file_path, dpi=200, poppler_path=poppler_path)
            for img in images:
                try:
                    txt = pytesseract.image_to_string(img, lang='spa')
                    text_parts.append(txt)
                except Exception:
                    continue
        else:
            # try opening as image
            with Image.open(file_path) as img:
                txt = pytesseract.image_to_string(img, lang='spa')
                text_parts.append(txt)
    except Exception:
        # last resort: try pytesseract directly on path
        try:
            txt = pytesseract.image_to_string(file_path, lang='spa')
            text_parts.append(txt)
        except Exception:
            pass

    text = "\n".join([t for t in text_parts if t])

    # Simple keyword-based classification (placeholder)
    classification = 'Otros'
    low = text.lower() if text else ''
    if 'contrato' in low:
        classification = 'Contrato'
    elif 'resolución' in low or 'resolucion' in low:
        classification = 'Resolución'
    elif 'memorando' in low:
        classification = 'Memorando'
    elif 'oficio' in low:
        classification = 'Oficio'
    elif 'dictamen' in low:
        classification = 'Dictamen'

    doc.pages_text = text
    doc.clasificacion = classification
    doc.save()

    return {'status': 'ok', 'document_id': document_id, 'classification': classification}
