"""
Core PDF generation service
"""

import io
import logging
import asyncio
from typing import Dict, Any, List, Optional
from datetime import datetime
from decimal import Decimal

from reportlab.lib.pagesizes import A4, letter, legal
from reportlab.lib.units import mm, inch
from reportlab.lib import colors
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak
from reportlab.platypus.flowables import Flowable
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_LEFT, TA_RIGHT, TA_CENTER, TA_JUSTIFY

# PyMuPDF for complex script rendering (Bengali, Arabic, etc.)
import pymupdf
import tempfile
import os

from src.models.document import PDFGenerationRequest
from src.utils.text_utils import text_processor
from src.utils.font_manager import font_manager
from src.utils.currency_formatter import currency_formatter, locale_manager
from src.utils.image_processor import image_processor, BackgroundFlowable, WatermarkFlowable
from src.utils.pymupdf_text_processor import pymupdf_processor
from src.services.template_engine import template_engine
from src.core.config import settings

logger = logging.getLogger(__name__)


class PDFGeneratorService:
    """Main PDF generation service"""
    
    def __init__(self):
        self.text_processor = text_processor
        self.font_manager = font_manager
        self.currency_formatter = currency_formatter
        self.locale_manager = locale_manager
        self.image_processor = image_processor
        self.template_engine = template_engine
        self.pymupdf_processor = pymupdf_processor
        self.page_sizes = {
            'A4': A4,
            'Letter': letter,
            'Legal': legal,
        }

        # Complex scripts that require PyMuPDF rendering
        self.complex_scripts = {
            'bengali', 'arabic', 'devanagari', 'thai', 'myanmar', 'khmer',
            'lao', 'tibetan', 'mongolian', 'sinhala', 'tamil', 'telugu',
            'kannada', 'malayalam', 'gujarati', 'gurmukhi', 'oriya'
        }
    
    async def generate_pdf(self, request: PDFGenerationRequest) -> io.BytesIO:
        """Generate PDF document from request"""
        try:
            logger.info(f"Generating PDF for document type: {request.type}")

            # Validate request
            await self.validate_request(request)

            # Check if complex script rendering is needed
            if self._needs_complex_script_rendering(request):
                logger.info("Complex scripts detected - using PyMuPDF for rendering")
                return await self._generate_pdf_with_pymupdf(request)
            else:
                logger.info("No complex scripts detected - using ReportLab for rendering")
                return await self._generate_pdf_with_reportlab(request)

        except Exception as e:
            logger.error(f"PDF generation failed: {e}", exc_info=True)
            raise

    async def _generate_pdf_with_reportlab(self, request: PDFGenerationRequest) -> io.BytesIO:
        """Generate PDF using ReportLab (for simple scripts)"""
        # Create PDF buffer
        buffer = io.BytesIO()

        # Setup document
        doc = self._create_document(buffer, request)

        # Build content
        story = await self._build_document_story(request)

        # Generate PDF
        doc.build(story)

        buffer.seek(0)
        return buffer

    async def _generate_pdf_with_pymupdf(self, request: PDFGenerationRequest) -> io.BytesIO:
        """Generate PDF using PyMuPDF (for complex scripts like Bengali)"""
        try:
            # Get page configuration
            config = request.config or {}
            page_size = self.page_sizes.get(config.page_size, A4)

            # Create PyMuPDF document
            doc = self.pymupdf_processor.create_document(page_size)
            page = self.pymupdf_processor.add_page(doc, page_size)

            # Build document content with PyMuPDF
            await self._build_pymupdf_content(page, request, page_size)

            # Save to buffer
            buffer = io.BytesIO()
            with tempfile.NamedTemporaryFile(suffix='.pdf', delete=False) as temp_file:
                temp_filename = temp_file.name

            try:
                # Save PyMuPDF document to temp file
                self.pymupdf_processor.save_document(doc, temp_filename)

                # Read temp file into buffer
                with open(temp_filename, 'rb') as f:
                    buffer.write(f.read())

                buffer.seek(0)
                return buffer

            finally:
                # Clean up temp file
                if os.path.exists(temp_filename):
                    os.unlink(temp_filename)

        except Exception as e:
            logger.error(f"PyMuPDF PDF generation failed: {e}", exc_info=True)
            # Fallback to ReportLab
            logger.warning("Falling back to ReportLab rendering")
            return await self._generate_pdf_with_reportlab(request)

    def _needs_complex_script_rendering(self, request: PDFGenerationRequest) -> bool:
        """
        Check if the document contains complex scripts that require PyMuPDF rendering
        """
        texts_to_check = []

        # Check company name and address
        if request.company:
            if hasattr(request.company, 'name') and request.company.name:
                texts_to_check.append(request.company.name)
            if hasattr(request.company, 'address') and request.company.address:
                texts_to_check.append(request.company.address)

        # Check billing address
        if request.billing_address:
            if hasattr(request.billing_address, 'name') and request.billing_address.name:
                texts_to_check.append(request.billing_address.name)
            if hasattr(request.billing_address, 'address') and request.billing_address.address:
                texts_to_check.append(request.billing_address.address)

        # Check shipping address
        if request.shipping_address:
            if hasattr(request.shipping_address, 'name') and request.shipping_address.name:
                texts_to_check.append(request.shipping_address.name)
            if hasattr(request.shipping_address, 'address') and request.shipping_address.address:
                texts_to_check.append(request.shipping_address.address)

        # Check product names
        for product in request.products:
            if product.name:
                texts_to_check.append(product.name)

        # Check notes and terms
        if request.notes:
            texts_to_check.append(request.notes)
        if request.terms:
            texts_to_check.append(request.terms)

        # Check for complex scripts
        for text in texts_to_check:
            if self._contains_complex_script(text):
                logger.info(f"Complex script detected in text: {text[:50]}...")
                return True

        return False

    def _contains_complex_script(self, text: str) -> bool:
        """
        Check if text contains complex scripts (Bengali, Arabic, Devanagari, etc.)
        """
        if not text:
            return False

        for char in text:
            code = ord(char)

            # Bengali script (U+0980-U+09FF)
            if 0x0980 <= code <= 0x09FF:
                return True
            # Arabic script (U+0600-U+06FF, U+0750-U+077F, U+08A0-U+08FF)
            elif (0x0600 <= code <= 0x06FF) or (0x0750 <= code <= 0x077F) or (0x08A0 <= code <= 0x08FF):
                return True
            # Devanagari script (U+0900-U+097F)
            elif 0x0900 <= code <= 0x097F:
                return True
            # Thai script (U+0E00-U+0E7F)
            elif 0x0E00 <= code <= 0x0E7F:
                return True
            # Myanmar script (U+1000-U+109F)
            elif 0x1000 <= code <= 0x109F:
                return True
            # Khmer script (U+1780-U+17FF)
            elif 0x1780 <= code <= 0x17FF:
                return True
            # Lao script (U+0E80-U+0EFF)
            elif 0x0E80 <= code <= 0x0EFF:
                return True
            # Tibetan script (U+0F00-U+0FFF)
            elif 0x0F00 <= code <= 0x0FFF:
                return True
            # Tamil script (U+0B80-U+0BFF)
            elif 0x0B80 <= code <= 0x0BFF:
                return True
            # Telugu script (U+0C00-U+0C7F)
            elif 0x0C00 <= code <= 0x0C7F:
                return True
            # Kannada script (U+0C80-U+0CFF)
            elif 0x0C80 <= code <= 0x0CFF:
                return True
            # Malayalam script (U+0D00-U+0D7F)
            elif 0x0D00 <= code <= 0x0D7F:
                return True
            # Gujarati script (U+0A80-U+0AFF)
            elif 0x0A80 <= code <= 0x0AFF:
                return True
            # Gurmukhi script (U+0A00-U+0A7F)
            elif 0x0A00 <= code <= 0x0A7F:
                return True
            # Oriya script (U+0B00-U+0B7F)
            elif 0x0B00 <= code <= 0x0B7F:
                return True
            # Sinhala script (U+0D80-U+0DFF)
            elif 0x0D80 <= code <= 0x0DFF:
                return True

        return False

    async def _build_pymupdf_content(self, page: pymupdf.Page, request: PDFGenerationRequest, page_size: tuple):
        """Build document content using PyMuPDF for complex script support"""
        try:
            margin = 50
            y_pos = margin
            max_width = page_size[0] - 2 * margin

            # Document title
            title_text = self._get_document_title(request.type)
            title_rect = (margin, y_pos, page_size[0] - margin, y_pos + 40)
            title_html = f'<h1 style="text-align: center; color: #333; margin: 0;">{title_text}</h1>'
            page.insert_htmlbox(title_rect, title_html)
            y_pos += 60

            # Document details
            if request.document_number or request.date:
                details_html = '<div style="font-size: 12px;">'
                if request.document_number:
                    details_html += f'<p style="margin: 2px 0;"><strong>Document Number:</strong> {request.document_number}</p>'
                if request.date:
                    details_html += f'<p style="margin: 2px 0;"><strong>Date:</strong> {request.date}</p>'
                if request.due_date and request.type == 'invoice':
                    details_html += f'<p style="margin: 2px 0;"><strong>Due Date:</strong> {request.due_date}</p>'
                details_html += '</div>'

                details_rect = (margin, y_pos, page_size[0] - margin, y_pos + 60)
                page.insert_htmlbox(details_rect, details_html)
                y_pos += 80

            # Company address
            if request.company:
                company_html = self._format_address_html(request.company, "Company")
                company_rect = (margin, y_pos, margin + max_width//3, y_pos + 120)
                page.insert_htmlbox(company_rect, company_html)

            # Billing address
            if request.billing_address:
                billing_html = self._format_address_html(request.billing_address, "Bill To")
                billing_rect = (margin + max_width//3 + 10, y_pos, margin + 2*max_width//3, y_pos + 120)
                page.insert_htmlbox(billing_rect, billing_html)

            # Shipping address
            if request.shipping_address:
                shipping_html = self._format_address_html(request.shipping_address, "Ship To")
                shipping_rect = (margin + 2*max_width//3 + 20, y_pos, page_size[0] - margin, y_pos + 120)
                page.insert_htmlbox(shipping_rect, shipping_html)

            y_pos += 140

            # Products table header
            products_header_html = '''
            <div style="background-color: #f0f0f0; padding: 8px; border: 1px solid #ccc; font-weight: bold;">
                Product Details
            </div>
            '''
            header_rect = (margin, y_pos, page_size[0] - margin, y_pos + 30)
            page.insert_htmlbox(header_rect, products_header_html)
            y_pos += 40

            # Products list (simplified)
            for i, product in enumerate(request.products):
                unit_price_str = self._format_currency(product.unit_price, product.currency)
                total_str = self._format_currency(product.total, product.currency)

                product_html = f'''
                <div style="border: 1px solid #ddd; padding: 8px; margin-bottom: 5px;">
                    <strong>{product.name}</strong><br/>
                    SKU: {product.sku or 'N/A'} | Qty: {product.qty} |
                    Unit Price: {unit_price_str} | Total: {total_str}
                </div>
                '''

                product_rect = (margin, y_pos, page_size[0] - margin, y_pos + 60)
                page.insert_htmlbox(product_rect, product_html)
                y_pos += 70

            # Totals section (simplified)
            totals = request.totals
            currency = totals.currency

            totals_html = f'''
            <div style="text-align: right; border: 2px solid #333; padding: 10px; background-color: #f9f9f9;">
                <p style="margin: 2px 0;">Subtotal: {self._format_currency(totals.subtotal, currency)}</p>
                <p style="margin: 2px 0;">Tax: {self._format_currency(totals.tax, currency)}</p>
                <p style="margin: 2px 0;">Discount: -{self._format_currency(totals.discount, currency)}</p>
                <p style="margin: 2px 0;">Shipping: {self._format_currency(totals.shipping, currency)}</p>
                <p style="margin: 8px 0 0 0; font-weight: bold; font-size: 14px;">
                    Total: {self._format_currency(totals.grand_total, currency)}
                </p>
            </div>
            '''

            totals_rect = (page_size[0] - 250, y_pos, page_size[0] - margin, y_pos + 120)
            page.insert_htmlbox(totals_rect, totals_html)
            y_pos += 140

            # Notes and terms (simplified)
            if request.notes or request.terms:
                footer_html = '<div>'
                if request.notes:
                    footer_html += f'<p style="margin: 5px 0;"><strong>Notes:</strong> {request.notes}</p>'
                if request.terms:
                    footer_html += f'<p style="margin: 5px 0;"><strong>Terms:</strong> {request.terms}</p>'
                footer_html += '</div>'

                # Make sure footer doesn't exceed page bounds
                footer_height = min(100, page_size[1] - y_pos - margin)
                if footer_height > 20:  # Only add if there's enough space
                    footer_rect = (margin, y_pos, page_size[0] - margin, y_pos + footer_height)
                    page.insert_htmlbox(footer_rect, footer_html)

            logger.info("PyMuPDF content built successfully with complex script support")

        except Exception as e:
            logger.error(f"Failed to build PyMuPDF content: {e}", exc_info=True)
            raise

    def _format_address_html(self, address, title: str) -> str:
        """Format address for HTML display with complex script support"""
        html = f'<div><h4 style="margin: 0 0 8px 0; color: #333;">{title}</h4>'

        if hasattr(address, 'name') and address.name:
            html += f'<p style="margin: 2px 0; font-weight: bold;">{address.name}</p>'

        if address.address:
            html += f'<p style="margin: 2px 0;">{address.address}</p>'

        # Add city, state, postal code
        location_parts = []
        if hasattr(address, 'city') and address.city:
            location_parts.append(address.city)
        if hasattr(address, 'state') and address.state:
            location_parts.append(address.state)
        if hasattr(address, 'postal_code') and address.postal_code:
            location_parts.append(address.postal_code)

        if location_parts:
            html += f'<p style="margin: 2px 0;">{", ".join(location_parts)}</p>'

        if hasattr(address, 'country') and address.country:
            html += f'<p style="margin: 2px 0;">{address.country}</p>'

        # Add contact info
        if hasattr(address, 'phone') and address.phone:
            html += f'<p style="margin: 2px 0;">Phone: {address.phone}</p>'

        if hasattr(address, 'email') and address.email:
            html += f'<p style="margin: 2px 0;">Email: {address.email}</p>'

        html += '</div>'
        return html

    async def _build_products_table_html(self, request: PDFGenerationRequest) -> str:
        """Build products table HTML with complex script support"""
        html = '''
        <table style="width: 100%; border-collapse: collapse; margin: 10px 0;">
            <thead>
                <tr style="background-color: #f0f0f0;">
                    <th style="border: 1px solid #ccc; padding: 8px; text-align: left;">Description</th>
                    <th style="border: 1px solid #ccc; padding: 8px; text-align: center;">SKU</th>
                    <th style="border: 1px solid #ccc; padding: 8px; text-align: center;">Qty</th>
                    <th style="border: 1px solid #ccc; padding: 8px; text-align: right;">Unit Price</th>
                    <th style="border: 1px solid #ccc; padding: 8px; text-align: right;">Total</th>
                </tr>
            </thead>
            <tbody>
        '''

        for i, product in enumerate(request.products):
            # Format currency values
            unit_price_str = self._format_currency(product.unit_price, product.currency)
            total_str = self._format_currency(product.total, product.currency)

            # Alternate row colors
            bg_color = '#f9f9f9' if i % 2 == 0 else '#ffffff'

            html += f'''
                <tr style="background-color: {bg_color};">
                    <td style="border: 1px solid #ccc; padding: 8px;">{product.name}</td>
                    <td style="border: 1px solid #ccc; padding: 8px; text-align: center;">{product.sku or ''}</td>
                    <td style="border: 1px solid #ccc; padding: 8px; text-align: center;">{product.qty}</td>
                    <td style="border: 1px solid #ccc; padding: 8px; text-align: right;">{unit_price_str}</td>
                    <td style="border: 1px solid #ccc; padding: 8px; text-align: right;">{total_str}</td>
                </tr>
            '''

        html += '''
            </tbody>
        </table>
        '''

        return html

    def _build_totals_html(self, request: PDFGenerationRequest) -> str:
        """Build totals section HTML"""
        totals = request.totals
        currency = totals.currency

        html = '''
        <div style="text-align: right;">
            <table style="margin-left: auto; border-collapse: collapse;">
        '''

        # Subtotal
        html += f'''
            <tr>
                <td style="padding: 4px 8px; text-align: right; font-weight: bold;">Subtotal:</td>
                <td style="padding: 4px 8px; text-align: right;">{self._format_currency(totals.subtotal, currency)}</td>
            </tr>
        '''

        # Discount
        if totals.discount > 0:
            html += f'''
            <tr>
                <td style="padding: 4px 8px; text-align: right; font-weight: bold;">Discount:</td>
                <td style="padding: 4px 8px; text-align: right;">-{self._format_currency(totals.discount, currency)}</td>
            </tr>
            '''

        # Shipping
        if totals.shipping > 0:
            html += f'''
            <tr>
                <td style="padding: 4px 8px; text-align: right; font-weight: bold;">Shipping:</td>
                <td style="padding: 4px 8px; text-align: right;">{self._format_currency(totals.shipping, currency)}</td>
            </tr>
            '''

        # Tax
        if totals.tax > 0:
            html += f'''
            <tr>
                <td style="padding: 4px 8px; text-align: right; font-weight: bold;">Tax:</td>
                <td style="padding: 4px 8px; text-align: right;">{self._format_currency(totals.tax, currency)}</td>
            </tr>
            '''

        # Total
        html += f'''
            <tr style="border-top: 2px solid #333; border-bottom: 2px solid #333;">
                <td style="padding: 8px; text-align: right; font-weight: bold; font-size: 14px;">Total:</td>
                <td style="padding: 8px; text-align: right; font-weight: bold; font-size: 14px;">{self._format_currency(totals.grand_total, currency)}</td>
            </tr>
        '''

        html += '''
            </table>
        </div>
        '''

        return html

    async def validate_request(self, request: PDFGenerationRequest) -> bool:
        """Validate PDF generation request"""
        try:
            # Basic validation
            if not request.products:
                raise ValueError("At least one product is required")
            
            if len(request.products) > settings.MAX_PRODUCTS_PER_DOCUMENT:
                raise ValueError(f"Too many products. Maximum allowed: {settings.MAX_PRODUCTS_PER_DOCUMENT}")
            
            # Validate totals
            # calculated_subtotal = sum(product.total for product in request.products)
            # if abs(calculated_subtotal - request.totals.subtotal) > Decimal('0.01'):
            #     raise ValueError("Subtotal doesn't match sum of product totals")
            
            # expected_total = request.totals.subtotal + request.totals.tax - request.totals.discount + request.totals.shipping
            # if abs(expected_total - request.totals.grand_total) > Decimal('0.01'):
            #     raise ValueError("Grand total calculation is incorrect")
            
            return True
            
        except Exception as e:
            logger.error(f"Request validation failed: {e}")
            raise
    
    def _create_document(self, buffer: io.BytesIO, request: PDFGenerationRequest) -> SimpleDocTemplate:
        """Create ReportLab document with proper settings"""
        config = request.config or {}

        # Get page size
        page_size = self.page_sizes.get(config.page_size, A4)

        # Get margins
        margin = config.page_margin or {}
        top_margin = margin.top * mm if margin.top else settings.DEFAULT_MARGIN_TOP * mm
        bottom_margin = margin.bottom * mm if margin.bottom else settings.DEFAULT_MARGIN_BOTTOM * mm
        left_margin = margin.left * mm if margin.left else settings.DEFAULT_MARGIN_LEFT * mm
        right_margin = margin.right * mm if margin.right else settings.DEFAULT_MARGIN_RIGHT * mm

        # Create document
        doc = SimpleDocTemplate(
            buffer,
            pagesize=page_size,
            topMargin=top_margin,
            bottomMargin=bottom_margin,
            leftMargin=left_margin,
            rightMargin=right_margin,
            title=f"{request.type.title()} {request.document_number or ''}".strip()
        )

        # Set up page template with background and watermark
        if config.background_template or config.watermark:
            try:
                from reportlab.platypus import PageTemplate, Frame

                def page_callback(canvas, doc):
                    """Draw background and watermark on each page"""
                    canvas.saveState()

                    # Draw background if specified
                    if config.background_template:
                        try:
                            background_url = config.background_template
                            bg_template = self.image_processor.create_background_template(
                                int(page_size[0]), int(page_size[1]), background_url, 0.1
                            )

                            if bg_template:
                                rl_image = self.image_processor.to_reportlab_image(bg_template)
                                if rl_image:
                                    canvas.drawImage(rl_image, 0, 0, page_size[0], page_size[1])
                        except Exception as e:
                            logger.warning(f"Failed to draw background on page {doc.page}: {e}")

                    # Draw watermark if specified
                    if config.watermark:
                        try:
                            # Set up watermark
                            canvas.setFillColorRGB(0.8, 0.8, 0.8, alpha=0.3)
                            canvas.setFont("Helvetica-Bold", 50)

                            # Calculate center position
                            text_width = canvas.stringWidth(config.watermark, "Helvetica-Bold", 50)
                            x = (page_size[0] - text_width) / 2
                            y = page_size[1] / 2

                            # Rotate and draw watermark
                            canvas.saveState()
                            canvas.translate(x + text_width/2, y)
                            canvas.rotate(45)
                            canvas.drawCentredString(0, 0, config.watermark)
                            canvas.restoreState()
                        except Exception as e:
                            logger.warning(f"Failed to draw watermark on page {doc.page}: {e}")

                    canvas.restoreState()

                # Create frame for content
                frame = Frame(
                    left_margin, bottom_margin,
                    page_size[0] - left_margin - right_margin,
                    page_size[1] - top_margin - bottom_margin,
                    id='normal'
                )

                # Create page template with callback
                page_template = PageTemplate(id='main', frames=frame, onPage=page_callback)
                doc.addPageTemplates([page_template])

                logger.debug("Page template with background/watermark configured successfully")
            except Exception as e:
                logger.warning(f"Failed to configure page template: {e}")

        return doc
    
    async def _build_document_story(self, request: PDFGenerationRequest) -> List[Flowable]:
        """Build the document content story using template engine"""
        story = []

        # Background will be handled in the page template, not as a flowable

        # Use template engine to build document
        template_story = await self.template_engine.generate_document(request)
        story.extend(template_story)

        # Watermark and background are now handled in page template callback

        return story
    
    async def _build_header(self, request: PDFGenerationRequest) -> List[Flowable]:
        """Build document header"""
        elements = []
        
        # Document title - FIXED: Use text_processor for multi-language support
        title_text = self._get_document_title(request.type)
        title_para = self.text_processor.create_paragraph(title_text, 'Title')
        elements.append(title_para)
        elements.append(Spacer(1, 12))
        
        return elements
    
    async def _build_addresses(self, request: PDFGenerationRequest) -> List[Flowable]:
        """Build company and customer address sections"""
        elements = []
        
        # Create address table
        company_addr = self._format_address(request.company, "Company")
        billing_addr = self._format_address(request.billing_address, "Bill To")
        
        # Add shipping address if different
        if request.shipping_address:
            shipping_addr = self._format_address(request.shipping_address, "Ship To")
            addr_data = [[company_addr, billing_addr, shipping_addr]]
            col_widths = [None, None, None]
        else:
            addr_data = [[company_addr, billing_addr]]
            col_widths = [None, None]
        
        addr_table = Table(addr_data, colWidths=col_widths)
        addr_table.setStyle(TableStyle([
            ('VALIGN', (0, 0), (-1, -1), 'TOP'),
            ('LEFTPADDING', (0, 0), (-1, -1), 0),
            ('RIGHTPADDING', (0, 0), (-1, -1), 12),
        ]))
        
        elements.append(addr_table)
        elements.append(Spacer(1, 20))
        
        return elements
    
    async def _build_document_details(self, request: PDFGenerationRequest) -> List[Flowable]:
        """Build document details section"""
        elements = []
        
        # Document details table
        details_data = []
        
        if request.document_number:
            details_data.append(['Document Number:', request.document_number])
        
        if request.date:
            details_data.append(['Date:', request.date])
        
        if request.due_date and request.type == 'invoice':
            details_data.append(['Due Date:', request.due_date])
        
        if details_data:
            details_table = Table(details_data, colWidths=[100, 200])
            details_table.setStyle(TableStyle([
                ('ALIGN', (0, 0), (0, -1), 'RIGHT'),
                ('ALIGN', (1, 0), (1, -1), 'LEFT'),
                ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, -1), 10),
                ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
            ]))
            
            elements.append(details_table)
            elements.append(Spacer(1, 20))
        
        return elements
    
    async def _build_products_table(self, request: PDFGenerationRequest) -> List[Flowable]:
        """Build products table with auto-pagination"""
        elements = []
        
        # Table headers
        headers = ['Description', 'SKU', 'Qty', 'Unit Price', 'Total']
        
        # Prepare table data
        table_data = [headers]
        
        for product in request.products:
            # Process product name for multi-language support
            processed_name, font_name, is_rtl = self.text_processor.process_text(product.name)
            
            # Format currency values
            unit_price_str = self._format_currency(product.unit_price, product.currency)
            total_str = self._format_currency(product.total, product.currency)
            
            row = [
                processed_name,
                product.sku or '',
                str(product.qty),
                unit_price_str,
                total_str
            ]
            table_data.append(row)
        
        # Create table
        table = Table(table_data, colWidths=[200, 80, 60, 80, 80])
        
        # Apply table style
        table.setStyle(TableStyle([
            # Header style
            ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, 0), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 10),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            
            # Data style
            ('ALIGN', (0, 1), (0, -1), 'LEFT'),  # Description
            ('ALIGN', (1, 1), (1, -1), 'CENTER'),  # SKU
            ('ALIGN', (2, 1), (2, -1), 'CENTER'),  # Qty
            ('ALIGN', (3, 1), (3, -1), 'RIGHT'),  # Unit Price
            ('ALIGN', (4, 1), (4, -1), 'RIGHT'),  # Total
            ('FONTNAME', (0, 1), (-1, -1), 'Helvetica'),
            ('FONTSIZE', (0, 1), (-1, -1), 9),
            ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.beige, colors.white]),
            ('GRID', (0, 0), (-1, -1), 1, colors.black),
        ]))
        
        elements.append(table)
        elements.append(Spacer(1, 20))
        
        return elements
    
    async def _build_totals(self, request: PDFGenerationRequest) -> List[Flowable]:
        """Build totals section"""
        elements = []
        
        totals = request.totals
        currency = totals.currency
        
        # Totals data
        totals_data = [
            ['Subtotal:', self._format_currency(totals.subtotal, currency)],
        ]
        
        if totals.discount > 0:
            totals_data.append(['Discount:', f'-{self._format_currency(totals.discount, currency)}'])
        
        if totals.shipping > 0:
            totals_data.append(['Shipping:', self._format_currency(totals.shipping, currency)])
        
        if totals.tax > 0:
            totals_data.append(['Tax:', self._format_currency(totals.tax, currency)])
        
        totals_data.append(['', ''])  # Separator
        totals_data.append(['Total:', self._format_currency(totals.grand_total, currency)])
        
        # Create totals table
        totals_table = Table(totals_data, colWidths=[100, 100])
        totals_table.setStyle(TableStyle([
            ('ALIGN', (0, 0), (0, -1), 'RIGHT'),
            ('ALIGN', (1, 0), (1, -1), 'RIGHT'),
            ('FONTNAME', (0, 0), (-1, -2), 'Helvetica'),
            ('FONTNAME', (0, -1), (-1, -1), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, -1), 10),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
            ('LINEBELOW', (0, -2), (-1, -2), 1, colors.black),
            ('LINEBELOW', (0, -1), (-1, -1), 2, colors.black),
        ]))
        
        # Right-align the totals table
        totals_wrapper = Table([[totals_table]], colWidths=[None])
        totals_wrapper.setStyle(TableStyle([
            ('ALIGN', (0, 0), (0, 0), 'RIGHT'),
        ]))
        
        elements.append(totals_wrapper)
        elements.append(Spacer(1, 20))
        
        return elements
    
    async def _build_footer(self, request: PDFGenerationRequest) -> List[Flowable]:
        """Build document footer"""
        elements = []
        
        # Add notes if present - FIXED: Use text_processor for multi-language support
        if request.notes:
            notes_para = self.text_processor.create_paragraph(f"<b>Notes:</b><br/>{request.notes}", 'Normal')
            elements.append(notes_para)
            elements.append(Spacer(1, 12))

        # Add terms if present - FIXED: Use text_processor for multi-language support
        if request.terms:
            terms_para = self.text_processor.create_paragraph(f"<b>Terms & Conditions:</b><br/>{request.terms}", 'Normal')
            elements.append(terms_para)
        
        return elements
    
    def _get_document_title(self, doc_type: str) -> str:
        """Get document title based on type"""
        titles = {
            'invoice': 'INVOICE',
            'credit_note': 'CREDIT NOTE',
            'delivery_note': 'DELIVERY NOTE'
        }
        return titles.get(doc_type, doc_type.upper())
    
    def _format_address(self, address, title: str) -> str:
        """Format address for display"""
        lines = [f"<b>{title}</b>"]
        
        if hasattr(address, 'name') and address.name:
            # Process name for multi-language support
            processed_name, _, _ = self.text_processor.process_text(address.name)
            lines.append(processed_name)
        
        if address.address:
            processed_addr, _, _ = self.text_processor.process_text(address.address)
            lines.append(processed_addr)
        
        # Add city, state, postal code
        location_parts = []
        if hasattr(address, 'city') and address.city:
            location_parts.append(address.city)
        if hasattr(address, 'state') and address.state:
            location_parts.append(address.state)
        if hasattr(address, 'postal_code') and address.postal_code:
            location_parts.append(address.postal_code)
        
        if location_parts:
            lines.append(', '.join(location_parts))
        
        if hasattr(address, 'country') and address.country:
            lines.append(address.country)
        
        # Add contact info
        if hasattr(address, 'phone') and address.phone:
            lines.append(f"Phone: {address.phone}")
        
        if hasattr(address, 'email') and address.email:
            lines.append(f"Email: {address.email}")
        
        return '<br/>'.join(lines)
    
    def _format_currency(self, amount: Decimal, currency: str, locale: str = None) -> str:
        """Format currency amount using locale-aware formatting"""
        try:
            return self.currency_formatter.format_currency_amount(amount, currency, locale)
        except Exception as e:
            logger.warning(f"Failed to format currency: {e}")
            # Fallback formatting
            return f"{amount:,.2f} {currency}"
    
    def _get_style(self, style_name: str) -> ParagraphStyle:
        """Get paragraph style"""
        styles = getSampleStyleSheet()
        
        if style_name in styles:
            return styles[style_name]
        
        # Create custom styles if needed
        if style_name == 'Title':
            return ParagraphStyle(
                'CustomTitle',
                parent=styles['Heading1'],
                fontSize=18,
                spaceAfter=30,
                alignment=TA_CENTER
            )
        
        return styles['Normal']
    
    async def get_available_fonts(self) -> List[str]:
        """Get list of available fonts"""
        return self.font_manager.get_available_fonts()
    
    async def test_text_rendering(self, text: str, language: str) -> Dict[str, Any]:
        """Test text rendering capabilities"""
        try:
            processed_text, font_name, is_rtl = self.text_processor.process_text(text)
            
            return {
                "supported": True,
                "original_text": text,
                "processed_text": processed_text,
                "font_used": font_name,
                "rtl_detected": is_rtl,
                "language": language
            }
        except Exception as e:
            logger.error(f"Text rendering test failed for {language}: {e}")
            return {
                "supported": False,
                "error": str(e),
                "language": language
            }
