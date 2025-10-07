"""
API routes for PDF generation
"""

from fastapi import APIRouter, HTTPException, Response
from fastapi.responses import StreamingResponse
import io
import time
import logging
from typing import Dict, Any

from src.models.document import PDFGenerationRequest, PDFGenerationResponse
from src.services.pdf_generator import PDFGeneratorService

logger = logging.getLogger(__name__)

pdf_router = APIRouter()

# Initialize PDF generator service
pdf_service = PDFGeneratorService()


@pdf_router.post("/generate", response_class=StreamingResponse)
async def generate_pdf(request: PDFGenerationRequest):
    """
    Generate a PDF document based on the provided request.
    
    Returns the PDF as a binary stream with appropriate headers.
    """
    start_time = time.time()
    
    try:
        logger.info(f"Starting PDF generation for document type: {request.type}")
        
        # Generate PDF
        pdf_buffer = await pdf_service.generate_pdf(request)
        
        # Calculate generation time
        generation_time_ms = int((time.time() - start_time) * 1000)
        
        # Prepare filename (sanitize for HTTP headers)
        doc_number = request.document_number or "document"
        # Remove non-ASCII characters for HTTP header compatibility
        safe_doc_number = "".join(c for c in doc_number if ord(c) < 128) or "document"
        filename = f"{request.type}_{safe_doc_number}.pdf"


        
        # Get buffer size
        pdf_buffer.seek(0, 2)  # Seek to end
        size_bytes = pdf_buffer.tell()
        pdf_buffer.seek(0)  # Reset to beginning
        
        logger.info(f"PDF generated successfully. Size: {size_bytes} bytes, Time: {generation_time_ms}ms")
        
        # Prepare headers with ASCII-safe values
        headers = {
            "Content-Disposition": f"attachment; filename={filename}",
            "X-Generation-Time-Ms": str(generation_time_ms),
            "X-File-Size-Bytes": str(size_bytes)
        }



        # Return PDF as streaming response
        return StreamingResponse(
            io.BytesIO(pdf_buffer.read()),
            media_type="application/pdf",
            headers=headers
        )
        
    except Exception as e:
        logger.error(f"PDF generation failed: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"PDF generation failed: {str(e)}"
        )


@pdf_router.post("/validate", response_model=PDFGenerationResponse)
async def validate_request(request: PDFGenerationRequest):
    """
    Validate a PDF generation request without generating the actual PDF.
    """
    try:
        # Perform validation
        validation_result = await pdf_service.validate_request(request)
        
        return PDFGenerationResponse(
            success=True,
            message="Request validation successful",
            filename=None,
            size_bytes=None,
            generation_time_ms=None
        )
        
    except Exception as e:
        logger.error(f"Request validation failed: {str(e)}")
        return PDFGenerationResponse(
            success=False,
            message=f"Validation failed: {str(e)}",
            filename=None,
            size_bytes=None,
            generation_time_ms=None
        )


@pdf_router.get("/fonts")
async def list_available_fonts():
    """
    List all available fonts in the system.
    """
    try:
        fonts = await pdf_service.get_available_fonts()
        return {
            "success": True,
            "fonts": fonts,
            "count": len(fonts)
        }
    except Exception as e:
        logger.error(f"Failed to list fonts: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Failed to list fonts: {str(e)}"
        )


@pdf_router.get("/test-languages")
async def test_language_support():
    """
    Test language support with sample text in various languages.
    """
    test_languages = [
        ("English", "Hello world!"),
        ("Deutsch", "Grüße für München, Straße"),
        ("Français", "Été, façade, cœur"),
        ("Español", "Próximo, acción, niño"),
        ("Português", "Informação, São Paulo"),
        ("Italiano", "Perché, città, caffè"),
        ("Polski", "Zażółć gęślą jaźń"),
        ("Nederlands", "één, twee, drie"),
        ("Türkçe", "İstasyon, çalışıyor mu?"),
        ("Русский", "Привет мир"),
        ("Ελληνικά", "Καλημέρα κόσμε"),
        ("العربية", "مرحبًا بالعالم"),
        ("বাংলা", "লিনাক্সে বাংলা ফন্ট ঠিক"),
        ("हिन्दी", "नमस्ते दुनिया"),
        ("ไทย", "สวัสดีชาวโลก"),
        ("中文", "你好, 世界"),
        ("日本語", "こんにちは世界"),
        ("한국어", "안녕하세요 세계"),
    ]
    
    try:
        results = []
        for language, text in test_languages:
            result = await pdf_service.test_text_rendering(text, language)
            results.append({
                "language": language,
                "text": text,
                "supported": result["supported"],
                "font_used": result.get("font_used"),
                "rtl_detected": result.get("rtl_detected", False)
            })
        
        return {
            "success": True,
            "language_tests": results,
            "total_tested": len(results),
            "supported_count": sum(1 for r in results if r["supported"])
        }
        
    except Exception as e:
        logger.error(f"Language test failed: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Language test failed: {str(e)}"
        )
