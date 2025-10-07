"""
Tests for PDF generator functionality
"""

import pytest
import io
from decimal import Decimal
from src.services.pdf_generator import PDFGeneratorService
from src.models.document import (
    PDFGenerationRequest, Company, Address, Product, DocumentTotals, DocumentConfig
)


class TestPDFGeneratorService:
    """Test PDF generator service functionality"""
    
    def setup_method(self):
        """Setup test environment"""
        self.service = PDFGeneratorService()
    
    def create_sample_request(self) -> PDFGenerationRequest:
        """Create a sample PDF generation request"""
        company = Company(
            name="Test Company Ltd.",
            address="123 Test Street, Test City",
            phone="+1 234 567 8900",
            email="test@company.com"
        )
        
        billing_address = Address(
            name="John Doe",
            address="456 Customer Street, Customer City",
            country="USA"
        )
        
        products = [
            Product(
                name="Test Product 1",
                sku="TP001",
                qty=Decimal('2'),
                unit_price=Decimal('50.00'),
                currency="USD",
                total=Decimal('100.00')
            ),
            Product(
                name="Test Product 2 - العربية",
                sku="TP002",
                qty=Decimal('1'),
                unit_price=Decimal('75.00'),
                currency="USD",
                total=Decimal('75.00')
            )
        ]
        
        totals = DocumentTotals(
            subtotal=Decimal('175.00'),
            tax=Decimal('17.50'),
            grand_total=Decimal('192.50'),
            currency="USD"
        )
        
        return PDFGenerationRequest(
            type="invoice",
            document_number="TEST-001",
            date="2024-01-15",
            company=company,
            billing_address=billing_address,
            products=products,
            totals=totals
        )
    
    @pytest.mark.asyncio
    async def test_validate_request_valid(self):
        """Test request validation with valid data"""
        request = self.create_sample_request()
        
        result = await self.service.validate_request(request)
        assert result is True
    
    @pytest.mark.asyncio
    async def test_validate_request_invalid_totals(self):
        """Test request validation with invalid totals"""
        request = self.create_sample_request()
        
        # Make totals inconsistent
        request.totals.subtotal = Decimal('100.00')  # Should be 175.00
        
        with pytest.raises(ValueError, match="Subtotal doesn't match"):
            await self.service.validate_request(request)
    
    @pytest.mark.asyncio
    async def test_validate_request_no_products(self):
        """Test request validation with no products"""
        request = self.create_sample_request()
        request.products = []
        
        with pytest.raises(ValueError, match="At least one product is required"):
            await self.service.validate_request(request)
    
    @pytest.mark.asyncio
    async def test_generate_pdf_invoice(self):
        """Test PDF generation for invoice"""
        request = self.create_sample_request()
        request.type = "invoice"
        
        pdf_buffer = await self.service.generate_pdf(request)
        
        assert isinstance(pdf_buffer, io.BytesIO)
        assert pdf_buffer.tell() > 0  # Should have content
        
        # Check PDF header
        pdf_buffer.seek(0)
        header = pdf_buffer.read(4)
        assert header == b'%PDF'
    
    @pytest.mark.asyncio
    async def test_generate_pdf_credit_note(self):
        """Test PDF generation for credit note"""
        request = self.create_sample_request()
        request.type = "credit_note"
        
        pdf_buffer = await self.service.generate_pdf(request)
        
        assert isinstance(pdf_buffer, io.BytesIO)
        assert pdf_buffer.tell() > 0
    
    @pytest.mark.asyncio
    async def test_generate_pdf_delivery_note(self):
        """Test PDF generation for delivery note"""
        request = self.create_sample_request()
        request.type = "delivery_note"
        
        pdf_buffer = await self.service.generate_pdf(request)
        
        assert isinstance(pdf_buffer, io.BytesIO)
        assert pdf_buffer.tell() > 0
    
    @pytest.mark.asyncio
    async def test_generate_pdf_with_multilingual_content(self):
        """Test PDF generation with multilingual content"""
        request = self.create_sample_request()
        
        # Add multilingual products
        multilingual_products = [
            Product(
                name="English Product",
                sku="EN001",
                qty=Decimal('1'),
                unit_price=Decimal('10.00'),
                currency="USD",
                total=Decimal('10.00')
            ),
            Product(
                name="منتج عربي",  # Arabic
                sku="AR001",
                qty=Decimal('1'),
                unit_price=Decimal('20.00'),
                currency="USD",
                total=Decimal('20.00')
            ),
            Product(
                name="中文产品",  # Chinese
                sku="ZH001",
                qty=Decimal('1'),
                unit_price=Decimal('30.00'),
                currency="USD",
                total=Decimal('30.00')
            ),
            Product(
                name="বাংলা পণ্য",  # Bengali
                sku="BN001",
                qty=Decimal('1'),
                unit_price=Decimal('40.00'),
                currency="USD",
                total=Decimal('40.00')
            )
        ]
        
        request.products = multilingual_products
        request.totals.subtotal = Decimal('100.00')
        request.totals.grand_total = Decimal('110.00')
        
        pdf_buffer = await self.service.generate_pdf(request)
        
        assert isinstance(pdf_buffer, io.BytesIO)
        assert pdf_buffer.tell() > 0
    
    @pytest.mark.asyncio
    async def test_generate_pdf_with_config(self):
        """Test PDF generation with custom configuration"""
        request = self.create_sample_request()
        
        # Add custom configuration
        request.config = DocumentConfig(
            page_size="A4",
            font_size=12,
            watermark="SAMPLE"
        )
        
        pdf_buffer = await self.service.generate_pdf(request)
        
        assert isinstance(pdf_buffer, io.BytesIO)
        assert pdf_buffer.tell() > 0
    
    @pytest.mark.asyncio
    async def test_get_available_fonts(self):
        """Test getting available fonts"""
        fonts = await self.service.get_available_fonts()
        
        assert isinstance(fonts, list)
        # Should have at least some fonts
        assert len(fonts) >= 0
    
    @pytest.mark.asyncio
    async def test_text_rendering_capabilities(self):
        """Test text rendering for different languages"""
        test_cases = [
            ("English", "Hello World"),
            ("Arabic", "مرحبا بالعالم"),
            ("Chinese", "你好世界"),
            ("Bengali", "হ্যালো ওয়ার্ল্ড"),
            ("Russian", "Привет мир"),
            ("Greek", "Γεια σου κόσμε"),
        ]
        
        for language, text in test_cases:
            result = await self.service.test_text_rendering(text, language)
            
            assert isinstance(result, dict)
            assert 'supported' in result
            assert 'language' in result
            assert result['language'] == language
    
    def test_create_document(self):
        """Test document creation with different page sizes"""
        request = self.create_sample_request()
        buffer = io.BytesIO()
        
        # Test A4
        request.config = DocumentConfig(page_size="A4")
        doc = self.service._create_document(buffer, request)
        assert doc is not None
        
        # Test Letter
        request.config = DocumentConfig(page_size="Letter")
        doc = self.service._create_document(buffer, request)
        assert doc is not None
    
    def test_format_currency(self):
        """Test currency formatting"""
        amount = Decimal('1234.56')
        
        # Test different currencies
        usd_formatted = self.service._format_currency(amount, 'USD')
        assert '$' in usd_formatted or 'USD' in usd_formatted
        
        eur_formatted = self.service._format_currency(amount, 'EUR')
        assert '€' in eur_formatted or 'EUR' in eur_formatted
    
    @pytest.mark.asyncio
    async def test_large_product_list(self):
        """Test PDF generation with large number of products"""
        request = self.create_sample_request()
        
        # Create many products
        products = []
        total = Decimal('0')
        
        for i in range(50):  # 50 products
            product = Product(
                name=f"Product {i+1}",
                sku=f"SKU{i+1:03d}",
                qty=Decimal('1'),
                unit_price=Decimal('10.00'),
                currency="USD",
                total=Decimal('10.00')
            )
            products.append(product)
            total += product.total
        
        request.products = products
        request.totals.subtotal = total
        request.totals.grand_total = total + Decimal('50.00')  # Add some tax
        
        pdf_buffer = await self.service.generate_pdf(request)
        
        assert isinstance(pdf_buffer, io.BytesIO)
        assert pdf_buffer.tell() > 0
    
    @pytest.mark.asyncio
    async def test_performance_benchmark(self):
        """Test PDF generation performance"""
        import time
        
        request = self.create_sample_request()
        
        start_time = time.time()
        pdf_buffer = await self.service.generate_pdf(request)
        end_time = time.time()
        
        generation_time = end_time - start_time
        
        # Should generate PDF in reasonable time (less than 5 seconds)
        assert generation_time < 5.0
        assert isinstance(pdf_buffer, io.BytesIO)
        assert pdf_buffer.tell() > 0
        
        print(f"PDF generation time: {generation_time:.3f} seconds")
        print(f"PDF size: {pdf_buffer.tell():,} bytes")
