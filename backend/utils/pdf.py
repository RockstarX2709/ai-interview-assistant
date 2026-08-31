import logging
from io import BytesIO
from pypdf import PdfReader

logger = logging.getLogger("app.utils.pdf")

def extract_text_from_pdf(file_bytes: bytes) -> str:
    """Extracts text content from PDF bytes using pypdf."""
    try:
        reader = PdfReader(BytesIO(file_bytes))
        text = ""
        num_pages = len(reader.pages)
        for page in reader.pages:
            page_text = page.extract_text()
            if page_text:
                text += page_text + "\n"
        
        logger.info("Successfully extracted text from PDF", extra={"pages": num_pages, "bytes": len(file_bytes)})
        return text
    except Exception as e:
        logger.error("Error reading PDF document", exc_info=True, extra={"bytes": len(file_bytes)})
        return ""
