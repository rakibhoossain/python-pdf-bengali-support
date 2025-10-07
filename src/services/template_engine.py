"""
Template engine for flexible document generation
Supports different document types and themes
"""

import logging
from typing import Dict, Any, List, Optional
from abc import ABC, abstractmethod
from reportlab.platypus import Flowable, Paragraph, Spacer, Table, TableStyle, Image
from reportlab.lib import colors
from reportlab.lib.units import mm, inch
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.enums import TA_LEFT, TA_RIGHT, TA_CENTER

from src.models.document import PDFGenerationRequest
from src.utils.text_utils import text_processor
from src.utils.currency_formatter import currency_formatter

logger = logging.getLogger(__name__)


class DocumentTemplate(ABC):
    """Abstract base class for document templates"""
    
    def __init__(self):
        self.text_processor = text_processor
        self.currency_formatter = currency_formatter
    
    @abstractmethod
    async def build_header(self, request: PDFGenerationRequest) -> List[Flowable]:
        """Build document header"""
        pass
    
    @abstractmethod
    async def build_body(self, request: PDFGenerationRequest) -> List[Flowable]:
        """Build document body"""
        pass
    
    @abstractmethod
    async def build_footer(self, request: PDFGenerationRequest) -> List[Flowable]:
        """Build document footer"""
        pass
    
    async def build_document(self, request: PDFGenerationRequest) -> List[Flowable]:
        """Build complete document"""
        story = []
        
        # Add header
        story.extend(await self.build_header(request))
        
        # Add body
        story.extend(await self.build_body(request))
        
        # Add footer
        story.extend(await self.build_footer(request))
        
        return story


class InvoiceTemplate(DocumentTemplate):
    """Template for invoice documents"""
    
    async def build_header(self, request: PDFGenerationRequest) -> List[Flowable]:
        """Build invoice header"""
        elements = []
        
        # Invoice title with multi-language support - could be "INVOICE", "চালান", "فاتورة", "发票", etc.
        title_text = "INVOICE"
        if hasattr(request, 'document_title') and request.document_title:
            title_text = request.document_title

        # Process title through multi-language text processor for any script
        title_paragraph = self.text_processor.create_paragraph(title_text, 'Heading1')

        # Apply custom styling for title with detected font
        title_style = ParagraphStyle(
            'InvoiceTitle',
            fontSize=24,
            textColor=colors.darkblue,
            spaceAfter=20,
            alignment=TA_CENTER,
            fontName=title_paragraph.style.fontName  # Use detected font
        )

        title = Paragraph(title_text, title_style)
        elements.append(title)
        
        # Company logo and info section
        if hasattr(request.company, 'logo') and request.company.logo:
            elements.extend(await self._build_logo_section(request))
        
        # Company and customer addresses
        elements.extend(await self._build_address_section(request))
        
        # Invoice details
        elements.extend(await self._build_invoice_details(request))
        
        return elements
    
    async def build_body(self, request: PDFGenerationRequest) -> List[Flowable]:
        """Build invoice body"""
        elements = []
        
        # Products table
        elements.extend(await self._build_products_table(request))
        
        # Totals section
        elements.extend(await self._build_totals_section(request))
        
        return elements
    
    async def build_footer(self, request: PDFGenerationRequest) -> List[Flowable]:
        """Build invoice footer"""
        elements = []
        
        # Payment terms
        if request.terms:
            elements.extend(await self._build_terms_section(request))
        
        # Notes
        if request.notes:
            elements.extend(await self._build_notes_section(request))
        
        # Footer text with multi-language support
        footer_text = "Thank you for your business! This invoice demonstrates multi-language support including Arabic(العربية), Bengali (বাংলা), Chinese (中文), Greek (Ελληνικά), Russian (Русский), and Japanese (日本語)"

        # Create footer paragraph with proper font detection
        footer_para = self.text_processor.create_paragraph(footer_text, 'Normal')

        # Apply custom styling for footer
        footer_style = ParagraphStyle(
            'Footer',
            fontSize=8,
            textColor=colors.grey,
            alignment=TA_CENTER,
            spaceAfter=10,
            fontName=footer_para.style.fontName  # Use detected font
        )

        footer_final = Paragraph(footer_text, footer_style)
        elements.append(Spacer(1, 20))
        elements.append(footer_final)
        
        return elements
    
    async def _build_logo_section(self, request: PDFGenerationRequest) -> List[Flowable]:
        """Build company logo section"""
        elements = []
        
        try:
            # This would need to be implemented to handle logo URLs or base64
            # For now, just add a placeholder
            logo_style = ParagraphStyle(
                'LogoPlaceholder',
                fontSize=12,
                textColor=colors.grey,
                alignment=TA_CENTER,
                spaceAfter=10
            )
            
            logo_placeholder = Paragraph("[Company Logo]", logo_style)
            elements.append(logo_placeholder)
            
        except Exception as e:
            logger.warning(f"Failed to add logo: {e}")
        
        return elements
    
    async def _build_address_section(self, request: PDFGenerationRequest) -> List[Flowable]:
        """Build address section"""
        elements = []
        
        # Create address table
        # Support multi-language address labels - could be "From:", "থেকে:", "من:", "来自:", etc.
        company_addr = await self._format_address(request.company, "From:")
        billing_addr = await self._format_address(request.billing_address, "Bill To:")  # Could be "বিল প্রাপক:", "إرسال الفاتورة إلى:", "账单地址:", etc.

        if request.shipping_address:
            shipping_addr = await self._format_address(request.shipping_address, "Ship To:")  # Could be "পাঠানোর ঠিকানা:", "الشحن إلى:", "收货地址:", etc.
            addr_data = [[company_addr, billing_addr, shipping_addr]]
            col_widths = [180, 180, 180]
        else:
            addr_data = [[company_addr, billing_addr]]
            col_widths = [270, 270]
        
        addr_table = Table(addr_data, colWidths=col_widths)
        addr_table.setStyle(TableStyle([
            ('VALIGN', (0, 0), (-1, -1), 'TOP'),
            ('LEFTPADDING', (0, 0), (-1, -1), 0),
            ('RIGHTPADDING', (0, 0), (-1, -1), 12),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 20),
        ]))
        
        elements.append(addr_table)
        
        return elements
    
    async def _build_invoice_details(self, request: PDFGenerationRequest) -> List[Flowable]:
        """Build invoice details section"""
        elements = []
        
        details_data = []

        if request.document_number:
            # Support multi-language labels - could be "Invoice Number:", "চালান নম্বর:", "رقم الفاتورة:", etc.
            label = self.text_processor.create_paragraph('Invoice Number:', 'Normal')
            value = self.text_processor.create_paragraph(request.document_number, 'Normal')
            details_data.append([label, value])

        if request.date:
            # Support multi-language labels - could be "Invoice Date:", "চালানের তারিখ:", "تاريخ الفاتورة:", etc.
            label = self.text_processor.create_paragraph('Invoice Date:', 'Normal')
            value = self.text_processor.create_paragraph(request.date, 'Normal')
            details_data.append([label, value])

        if request.due_date:
            # Support multi-language labels - could be "Due Date:", "পরিশোধের তারিখ:", "تاريخ الاستحقاق:", etc.
            label = self.text_processor.create_paragraph('Due Date:', 'Normal')
            value = self.text_processor.create_paragraph(request.due_date, 'Normal')
            details_data.append([label, value])
        
        if details_data:
            details_table = Table(details_data, colWidths=[120, 150])
            details_table.setStyle(TableStyle([
                ('ALIGN', (0, 0), (0, -1), 'RIGHT'),
                ('ALIGN', (1, 0), (1, -1), 'LEFT'),
                ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, -1), 10),
                ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
                ('TOPPADDING', (0, 0), (-1, -1), 6),
            ]))
            
            # Right-align the details table
            details_wrapper = Table([[details_table]], colWidths=[None])
            details_wrapper.setStyle(TableStyle([
                ('ALIGN', (0, 0), (0, 0), 'RIGHT'),
            ]))
            
            elements.append(details_wrapper)
            elements.append(Spacer(1, 20))
        
        return elements
    
    async def _build_products_table(self, request: PDFGenerationRequest) -> List[Flowable]:
        """Build products table"""
        elements = []
        
        # Table headers with multi-language support
        header_texts = ['Description', 'SKU', 'Qty', 'Unit Price', 'Total']

        # Create header paragraphs with proper font detection for any script
        headers = []
        for header_text in header_texts:
            # Process each header through multi-language text processor
            header_paragraph = self.text_processor.create_paragraph(header_text, 'Normal')
            headers.append(header_paragraph)

        table_data = [headers]
        
        # Add products
        for product in request.products:
            # Create proper Paragraph for product name with multi-language support
            name_paragraph = self.text_processor.create_paragraph(product.name, 'Normal')

            # Create description paragraph if available
            if hasattr(product, 'description') and product.description:
                desc_paragraph = self.text_processor.create_paragraph(product.description, 'Normal')
                # Combine name and description
                combined_text = f"{product.name}<br/>{product.description}"
                name_paragraph = self.text_processor.create_paragraph(combined_text, 'Normal')

            unit_price_str = self._format_currency(product.unit_price, product.currency)
            total_str = self._format_currency(product.total, product.currency)

            row = [
                name_paragraph,
                product.sku or '',
                str(product.qty),
                unit_price_str,
                total_str
            ]
            table_data.append(row)
        
        # Create table
        table = Table(table_data, colWidths=[220, 80, 60, 80, 80])
        
        # Apply styling
        table.setStyle(TableStyle([
            # Header
            ('BACKGROUND', (0, 0), (-1, 0), colors.darkblue),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, 0), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 11),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            
            # Data rows
            ('ALIGN', (0, 1), (0, -1), 'LEFT'),    # Description
            ('ALIGN', (1, 1), (1, -1), 'CENTER'),  # SKU
            ('ALIGN', (2, 1), (2, -1), 'CENTER'),  # Qty
            ('ALIGN', (3, 1), (3, -1), 'RIGHT'),   # Unit Price
            ('ALIGN', (4, 1), (4, -1), 'RIGHT'),   # Total
            ('FONTNAME', (0, 1), (-1, -1), 'Helvetica'),
            ('FONTSIZE', (0, 1), (-1, -1), 9),
            ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.lightgrey, colors.white]),
            ('GRID', (0, 0), (-1, -1), 1, colors.black),
            ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ]))
        
        elements.append(table)
        elements.append(Spacer(1, 20))
        
        return elements
    
    async def _build_totals_section(self, request: PDFGenerationRequest) -> List[Flowable]:
        """Build totals section"""
        elements = []
        
        totals = request.totals
        currency = totals.currency
        
        # Build totals data with multi-language support for all labels
        totals_data = []

        # Subtotal - could be "Subtotal:", "উপমোট:", "المجموع الفرعي:", "小计:", etc.
        subtotal_label = self.text_processor.create_paragraph('Subtotal:', 'Normal')
        subtotal_value = self.text_processor.create_paragraph(self._format_currency(totals.subtotal, currency), 'Normal')
        totals_data.append([subtotal_label, subtotal_value])

        # Discount - could be "Discount:", "ছাড়:", "خصم:", "折扣:", etc.
        if totals.discount > 0:
            discount_label = self.text_processor.create_paragraph('Discount:', 'Normal')
            discount_value = self.text_processor.create_paragraph(f'-{self._format_currency(totals.discount, currency)}', 'Normal')
            totals_data.append([discount_label, discount_value])

        # Shipping - could be "Shipping:", "পরিবহন:", "الشحن:", "运费:", etc.
        if totals.shipping > 0:
            shipping_label = self.text_processor.create_paragraph('Shipping:', 'Normal')
            shipping_value = self.text_processor.create_paragraph(self._format_currency(totals.shipping, currency), 'Normal')
            totals_data.append([shipping_label, shipping_value])

        # Tax - could be "Tax:", "কর:", "ضريبة:", "税:", etc.
        if totals.tax > 0:
            tax_label = self.text_processor.create_paragraph('Tax:', 'Normal')
            tax_value = self.text_processor.create_paragraph(self._format_currency(totals.tax, currency), 'Normal')
            totals_data.append([tax_label, tax_value])

        # Total - could be "TOTAL:", "মোট:", "المجموع:", "总计:", etc.
        totals_data.append(['', ''])  # Separator
        total_label = self.text_processor.create_paragraph('TOTAL:', 'Normal')
        total_value = self.text_processor.create_paragraph(self._format_currency(totals.grand_total, currency), 'Normal')
        totals_data.append([total_label, total_value])
        
        # Create totals table
        totals_table = Table(totals_data, colWidths=[100, 120])
        totals_table.setStyle(TableStyle([
            ('ALIGN', (0, 0), (0, -1), 'RIGHT'),
            ('ALIGN', (1, 0), (1, -1), 'RIGHT'),
            ('FONTNAME', (0, 0), (-1, -2), 'Helvetica'),
            ('FONTNAME', (0, -1), (-1, -1), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, -2), 10),
            ('FONTSIZE', (0, -1), (-1, -1), 12),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
            ('TOPPADDING', (0, 0), (-1, -1), 6),
            ('LINEBELOW', (0, -2), (-1, -2), 1, colors.black),
            ('LINEBELOW', (0, -1), (-1, -1), 2, colors.darkblue),
            ('BACKGROUND', (0, -1), (-1, -1), colors.lightgrey),
        ]))
        
        # Right-align the totals
        totals_wrapper = Table([[totals_table]], colWidths=[None])
        totals_wrapper.setStyle(TableStyle([
            ('ALIGN', (0, 0), (0, 0), 'RIGHT'),
        ]))
        
        elements.append(totals_wrapper)
        elements.append(Spacer(1, 30))
        
        return elements
    
    async def _build_terms_section(self, request: PDFGenerationRequest) -> List[Flowable]:
        """Build terms and conditions section"""
        elements = []
        
        terms_style = ParagraphStyle(
            'Terms',
            fontSize=9,
            textColor=colors.black,
            spaceAfter=10,
            leftIndent=0,
            rightIndent=0
        )
        
        # Support multi-language terms title - could be "Terms & Conditions:", "শর্তাবলী:", "الشروط والأحكام:", "条款:", etc.
        terms_title_text = "<b>Terms & Conditions:</b>"
        terms_title = self.text_processor.create_paragraph(terms_title_text, 'Normal')
        terms_content = self.text_processor.create_paragraph(request.terms, 'Normal')
        
        elements.append(terms_title)
        elements.append(terms_content)
        
        return elements
    
    async def _build_notes_section(self, request: PDFGenerationRequest) -> List[Flowable]:
        """Build notes section"""
        elements = []
        
        notes_style = ParagraphStyle(
            'Notes',
            fontSize=9,
            textColor=colors.black,
            spaceAfter=10,
            leftIndent=0,
            rightIndent=0
        )
        
        # Support multi-language notes title - could be "Notes:", "নোট:", "ملاحظات:", "备注:", etc.
        notes_title_text = "<b>Notes:</b>"
        notes_title = self.text_processor.create_paragraph(notes_title_text, 'Normal')
        notes_content = self.text_processor.create_paragraph(request.notes, 'Normal')
        
        elements.append(notes_title)
        elements.append(notes_content)
        
        return elements
    
    async def _format_address(self, address, title: str) -> Flowable:
        """Format address for display with multi-language support"""
        lines = []

        # Add title with bold formatting - support multi-language titles
        lines.append(f"<b>{title}</b>")

        if hasattr(address, 'name') and address.name:
            lines.append(address.name)

        if address.address:
            lines.append(address.address)

        # Location info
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

        # Contact info
        if hasattr(address, 'phone') and address.phone:
            lines.append(f"Phone: {address.phone}")

        if hasattr(address, 'email') and address.email:
            lines.append(f"Email: {address.email}")

        # CRITICAL FIX: Use text_processor.create_paragraph for multi-language support
        address_text = '<br/>'.join(lines)
        return self.text_processor.create_paragraph(address_text, 'Normal')
    
    def _format_currency(self, amount, currency: str, locale: str = None) -> str:
        """Format currency amount using locale-aware formatting"""
        return self.currency_formatter.format_currency_amount(amount, currency, locale)


class CreditNoteTemplate(InvoiceTemplate):
    """Template for credit note documents"""
    
    async def build_header(self, request: PDFGenerationRequest) -> List[Flowable]:
        """Build credit note header"""
        elements = []
        
        # Credit note title with multi-language support - could be "CREDIT NOTE", "ক্রেডিট নোট", "مذكرة ائتمان", "贷项通知单", etc.
        title_text = "CREDIT NOTE"
        # Process title through multi-language text processor for any script
        title_paragraph = self.text_processor.create_paragraph(title_text, 'Heading1')

        title_style = ParagraphStyle(
            'CreditNoteTitle',
            fontSize=24,
            textColor=colors.darkred,
            spaceAfter=20,
            alignment=TA_CENTER,
            fontName=title_paragraph.style.fontName  # Use detected font
        )

        title = Paragraph(title_text, title_style)
        elements.append(title)
        
        # Reuse invoice header logic but with different styling
        if hasattr(request.company, 'logo') and request.company.logo:
            elements.extend(await self._build_logo_section(request))
        
        elements.extend(await self._build_address_section(request))
        elements.extend(await self._build_credit_note_details(request))
        
        return elements
    
    async def _build_credit_note_details(self, request: PDFGenerationRequest) -> List[Flowable]:
        """Build credit note specific details"""
        elements = []
        
        details_data = []
        
        if request.document_number:
            details_data.append(['Credit Note Number:', request.document_number])
        
        if request.date:
            details_data.append(['Date:', request.date])
        
        # Add reference to original invoice if available
        # This could be added to the model in the future
        
        if details_data:
            details_table = Table(details_data, colWidths=[140, 150])
            details_table.setStyle(TableStyle([
                ('ALIGN', (0, 0), (0, -1), 'RIGHT'),
                ('ALIGN', (1, 0), (1, -1), 'LEFT'),
                ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, -1), 10),
                ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
                ('TOPPADDING', (0, 0), (-1, -1), 6),
            ]))
            
            details_wrapper = Table([[details_table]], colWidths=[None])
            details_wrapper.setStyle(TableStyle([
                ('ALIGN', (0, 0), (0, 0), 'RIGHT'),
            ]))
            
            elements.append(details_wrapper)
            elements.append(Spacer(1, 20))
        
        return elements


class DeliveryNoteTemplate(DocumentTemplate):
    """Template for delivery note documents"""
    
    async def build_header(self, request: PDFGenerationRequest) -> List[Flowable]:
        """Build delivery note header"""
        elements = []
        
        # Delivery note title with multi-language support - could be "DELIVERY NOTE", "ডেলিভারি নোট", "مذكرة تسليم", "交货单", etc.
        title_text = "DELIVERY NOTE"
        # Process title through multi-language text processor for any script
        title_paragraph = self.text_processor.create_paragraph(title_text, 'Heading1')

        title_style = ParagraphStyle(
            'DeliveryNoteTitle',
            fontSize=24,
            textColor=colors.darkgreen,
            spaceAfter=20,
            alignment=TA_CENTER,
            fontName=title_paragraph.style.fontName  # Use detected font
        )

        title = Paragraph(title_text, title_style)
        elements.append(title)
        
        # Company and addresses
        elements.extend(await self._build_address_section(request))
        elements.extend(await self._build_delivery_details(request))
        
        return elements
    
    async def build_body(self, request: PDFGenerationRequest) -> List[Flowable]:
        """Build delivery note body"""
        elements = []
        
        # Products table (without prices for delivery notes)
        elements.extend(await self._build_delivery_items_table(request))
        
        return elements
    
    async def build_footer(self, request: PDFGenerationRequest) -> List[Flowable]:
        """Build delivery note footer"""
        elements = []
        
        # Signature section
        elements.extend(await self._build_signature_section())
        
        # Notes
        if request.notes:
            elements.extend(await self._build_notes_section(request))
        
        return elements
    
    async def _build_address_section(self, request: PDFGenerationRequest) -> List[Flowable]:
        """Build address section for delivery note"""
        elements = []
        
        # Support multi-language address labels for delivery notes
        company_addr = await self._format_address(request.company, "From:")  # Could be "থেকে:", "من:", "来自:", etc.

        # For delivery notes, shipping address is primary
        if request.shipping_address:
            shipping_addr = await self._format_address(request.shipping_address, "Deliver To:")  # Could be "ডেলিভার করুন:", "التسليم إلى:", "交付至:", etc.
            addr_data = [[company_addr, shipping_addr]]
        else:
            billing_addr = await self._format_address(request.billing_address, "Deliver To:")  # Could be "ডেলিভার করুন:", "التسليم إلى:", "交付至:", etc.
            addr_data = [[company_addr, billing_addr]]
        
        addr_table = Table(addr_data, colWidths=[270, 270])
        addr_table.setStyle(TableStyle([
            ('VALIGN', (0, 0), (-1, -1), 'TOP'),
            ('LEFTPADDING', (0, 0), (-1, -1), 0),
            ('RIGHTPADDING', (0, 0), (-1, -1), 12),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 20),
        ]))
        
        elements.append(addr_table)
        
        return elements
    
    async def _build_delivery_details(self, request: PDFGenerationRequest) -> List[Flowable]:
        """Build delivery note details"""
        elements = []
        
        details_data = []
        
        if request.document_number:
            details_data.append(['Delivery Note Number:', request.document_number])
        
        if request.date:
            details_data.append(['Delivery Date:', request.date])
        
        if details_data:
            details_table = Table(details_data, colWidths=[150, 150])
            details_table.setStyle(TableStyle([
                ('ALIGN', (0, 0), (0, -1), 'RIGHT'),
                ('ALIGN', (1, 0), (1, -1), 'LEFT'),
                ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
                ('FONTSIZE', (0, 0), (-1, -1), 10),
                ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
                ('TOPPADDING', (0, 0), (-1, -1), 6),
            ]))
            
            details_wrapper = Table([[details_table]], colWidths=[None])
            details_wrapper.setStyle(TableStyle([
                ('ALIGN', (0, 0), (0, 0), 'RIGHT'),
            ]))
            
            elements.append(details_wrapper)
            elements.append(Spacer(1, 20))
        
        return elements
    
    async def _build_delivery_items_table(self, request: PDFGenerationRequest) -> List[Flowable]:
        """Build delivery items table (no prices)"""
        elements = []
        
        # Table headers for delivery note
        headers = ['Description', 'SKU', 'Quantity Delivered']
        table_data = [headers]
        
        # Add products
        for product in request.products:
            processed_name, _, _ = text_processor.process_text(product.name)
            
            row = [
                processed_name,
                product.sku or '',
                str(product.qty)
            ]
            table_data.append(row)
        
        # Create table
        table = Table(table_data, colWidths=[300, 100, 120])
        
        # Apply styling
        table.setStyle(TableStyle([
            # Header
            ('BACKGROUND', (0, 0), (-1, 0), colors.darkgreen),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, 0), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 11),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            
            # Data rows
            ('ALIGN', (0, 1), (0, -1), 'LEFT'),    # Description
            ('ALIGN', (1, 1), (1, -1), 'CENTER'),  # SKU
            ('ALIGN', (2, 1), (2, -1), 'CENTER'),  # Quantity
            ('FONTNAME', (0, 1), (-1, -1), 'Helvetica'),
            ('FONTSIZE', (0, 1), (-1, -1), 9),
            ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.lightgrey, colors.white]),
            ('GRID', (0, 0), (-1, -1), 1, colors.black),
            ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ]))
        
        elements.append(table)
        elements.append(Spacer(1, 30))
        
        return elements
    
    async def _build_signature_section(self) -> List[Flowable]:
        """Build signature section for delivery confirmation"""
        elements = []
        
        # Support multi-language signature labels
        delivered_by = self.text_processor.create_paragraph('Delivered by:', 'Normal')  # Could be "ডেলিভার করেছেন:", "تم التسليم بواسطة:", "交付人:", etc.
        received_by = self.text_processor.create_paragraph('Received by:', 'Normal')    # Could be "গ্রহণকারী:", "تم الاستلام بواسطة:", "接收人:", etc.
        signature_label1 = self.text_processor.create_paragraph('Signature: ___________________', 'Normal')  # Could be "স্বাক্ষর:", "التوقيع:", "签名:", etc.
        signature_label2 = self.text_processor.create_paragraph('Signature: ___________________', 'Normal')
        date_label1 = self.text_processor.create_paragraph('Date: ___________________', 'Normal')  # Could be "তারিখ:", "التاريخ:", "日期:", etc.
        date_label2 = self.text_processor.create_paragraph('Date: ___________________', 'Normal')

        signature_data = [
            [delivered_by, received_by],
            ['', ''],
            [signature_label1, signature_label2],
            ['', ''],
            [date_label1, date_label2],
        ]
        
        signature_table = Table(signature_data, colWidths=[270, 270])
        signature_table.setStyle(TableStyle([
            ('FONTNAME', (0, 0), (-1, -1), 'Helvetica'),
            ('FONTSIZE', (0, 0), (-1, -1), 10),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 10),
            ('TOPPADDING', (0, 0), (-1, -1), 10),
            ('VALIGN', (0, 0), (-1, -1), 'TOP'),
        ]))
        
        elements.append(signature_table)
        
        return elements
    
    async def _format_address(self, address, title: str) -> Flowable:
        """Format address for delivery note with multi-language support"""
        lines = []

        # Add title with bold formatting - support multi-language titles
        lines.append(f"<b>{title}</b>")

        if hasattr(address, 'name') and address.name:
            lines.append(address.name)

        if address.address:
            lines.append(address.address)

        # Location info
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

        # Contact info
        if hasattr(address, 'phone') and address.phone:
            lines.append(f"Phone: {address.phone}")

        # CRITICAL FIX: Use text_processor.create_paragraph for multi-language support
        address_text = '<br/>'.join(lines)
        return self.text_processor.create_paragraph(address_text, 'Normal')
    
    async def _build_notes_section(self, request: PDFGenerationRequest) -> List[Flowable]:
        """Build notes section"""
        elements = []
        
        notes_style = ParagraphStyle(
            'Notes',
            fontSize=9,
            textColor=colors.black,
            spaceAfter=10,
            leftIndent=0,
            rightIndent=0
        )
        
        # Support multi-language delivery notes title - could be "Delivery Notes:", "ডেলিভারি নোট:", "ملاحظات التسليم:", "交货备注:", etc.
        notes_title_text = "<b>Delivery Notes:</b>"
        notes_title = self.text_processor.create_paragraph(notes_title_text, 'Normal')
        notes_content = self.text_processor.create_paragraph(request.notes, 'Normal')
        
        elements.append(notes_title)
        elements.append(notes_content)
        
        return elements


class TemplateEngine:
    """Template engine for document generation"""
    
    def __init__(self):
        self.templates = {
            'invoice': InvoiceTemplate(),
            'credit_note': CreditNoteTemplate(),
            'delivery_note': DeliveryNoteTemplate(),
        }
    
    async def generate_document(self, request: PDFGenerationRequest) -> List[Flowable]:
        """Generate document using appropriate template"""
        template = self.templates.get(request.type)
        
        if not template:
            raise ValueError(f"Unsupported document type: {request.type}")
        
        return await template.build_document(request)
    
    def get_available_templates(self) -> List[str]:
        """Get list of available document templates"""
        return list(self.templates.keys())


# Global template engine instance
template_engine = TemplateEngine()
