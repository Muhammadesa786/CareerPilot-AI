import io
import logging
from typing import Optional
from pypdf import PdfReader
from PIL import Image
from google import genai
from google.genai import types

logger = logging.getLogger("document_parser")

def extract_text_from_pdf_local(pdf_bytes: bytes) -> str:
    """Attempts to extract text locally using pypdf."""
    try:
        reader = PdfReader(io.BytesIO(pdf_bytes))
        text = ""
        for page in reader.pages:
            page_text = page.extract_text()
            if page_text:
                text += page_text + "\n"
        return text.strip()
    except Exception as e:
        logger.warning(f"Local PDF extraction failed: {e}")
        return ""

def parse_document(
    file_bytes: bytes,
    file_name: str,
    mime_type: str,
    gemini_client: Optional[genai.Client] = None
) -> str:
    """
    Parses a document (PDF, PNG, JPG, or TXT) and returns its text content.
    Uses multimodal vision/PDF parsing via Gemini if local extraction is insufficient or if it is an image.
    """
    logger.info(f"Parsing document: {file_name} (Mime: {mime_type})")
    
    file_ext = file_name.split(".")[-1].lower()
    
    # 1. Plain text files
    if file_ext == "txt" or mime_type.startswith("text/"):
        try:
            return file_bytes.decode("utf-8")
        except UnicodeDecodeError:
            try:
                return file_bytes.decode("latin1")
            except Exception as e:
                return f"Error decoding text file: {str(e)}"
    
    # 2. PDF Files
    if file_ext == "pdf" or mime_type == "application/pdf":
        local_text = extract_text_from_pdf_local(file_bytes)
        # If we successfully extracted substantial text, return it.
        if len(local_text) > 150:
            logger.info("Successfully extracted text locally from PDF.")
            return local_text
        
        # If local text is empty or very short (likely scanned image PDF), use Gemini Multimodal PDF parsing
        if gemini_client:
            logger.info("PDF appears to be scanned or image-only. Falling back to Gemini Multimodal PDF parsing...")
            try:
                response = gemini_client.models.generate_content(
                    model="gemini-2.5-flash",
                    contents=[
                        types.Part.from_bytes(
                            data=file_bytes,
                            mime_type="application/pdf",
                        ),
                        "You are an expert document OCR and parser. Extract all textual content, sections, titles, and details from this resume. Maintain the logical structure and formatting."
                    ]
                )
                if response.text:
                    return response.text.strip()
            except Exception as e:
                logger.error(f"Gemini Multimodal PDF parsing failed: {e}")
                return local_text if local_text else f"Error: Failed to extract text from PDF (Local extract was empty and Gemini API failed: {e})"
        else:
            return local_text if local_text else "Error: PDF seems to be an image/scanned document, and no Gemini API client is available for OCR parsing."

    # 3. Image Files (PNG, JPEG, WebP, etc.)
    if mime_type.startswith("image/") or file_ext in ["png", "jpg", "jpeg", "webp"]:
        if not gemini_client:
            return "Error: Cannot parse image resumes without a Gemini API Key (Multimodal Vision API required)."
        
        logger.info("Image detected. Invoking Gemini Multimodal Vision OCR...")
        try:
            # Validate image loading using PIL
            image = Image.open(io.BytesIO(file_bytes))
            
            response = gemini_client.models.generate_content(
                model="gemini-2.5-flash",
                contents=[
                    types.Part.from_bytes(
                        data=file_bytes,
                        mime_type=mime_type if mime_type.startswith("image/") else f"image/{file_ext if file_ext != 'jpg' else 'jpeg'}",
                    ),
                    "You are an expert document parser. Read this resume image and extract all text, structure, dates, and experience blocks into a clear markdown-formatted text profile."
                ]
            )
            if response.text:
                return response.text.strip()
            else:
                return "Error: Gemini Vision returned empty response."
        except Exception as e:
            logger.error(f"Gemini Multimodal Vision OCR failed: {e}")
            return f"Error: Gemini Multimodal OCR failed to parse image ({e})"

    return "Error: Unsupported file format. Please upload PDF, PNG, JPG, or TXT."
