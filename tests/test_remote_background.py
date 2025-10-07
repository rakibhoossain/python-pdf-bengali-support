"""
Tests for remote background template functionality
"""

import pytest
import io
from decimal import Decimal
from src.services.pdf_generator import PDFGeneratorService
from src.utils.image_processor import ImageProcessor
from src.models.document import (
    PDFGenerationRequest, Company, Address, Product, DocumentTotals, DocumentConfig
)


class TestRemoteBackgroundTemplate:
    """Test remote background template functionality"""
    
    def setup_method(self):
        """Setup test environment"""
        self.service = PDFGeneratorService()
        self.image_processor = ImageProcessor()
    
    def create_sample_request_with_aws_background(self) -> PDFGenerationRequest:
        """Create a sample PDF generation request with AWS background"""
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
            )
        ]
        
        totals = DocumentTotals(
            subtotal=Decimal('100.00'),
            tax=Decimal('10.00'),
            grand_total=Decimal('110.00'),
            currency="USD"
        )
        
        config = DocumentConfig(
            page_size="A4",
            background_template="https://drm-file.fra1.digitaloceanspaces.com/invoice_watermark/user_id_2455_1665995537.jpg",
            watermark="SAMPLE"
        )
        
        return PDFGenerationRequest(
            type="invoice",
            document_number="TEST-AWS-001",
            date="2024-01-15",
            company=company,
            billing_address=billing_address,
            products=products,
            totals=totals,
            config=config
        )
    
    @pytest.mark.asyncio
    async def test_aws_background_template_loading(self):
        """Test loading background template from AWS DigitalOcean Spaces"""
        aws_url = "https://drm-file.fra1.digitaloceanspaces.com/invoice_watermark/user_id_2455_1665995537.jpg"
        
        # Test image loading
        image = self.image_processor.load_image(aws_url)
        
        # Should successfully load the image
        assert image is not None
        assert hasattr(image, 'size')
        assert image.size[0] > 0
        assert image.size[1] > 0
        
        print(f"AWS image loaded successfully: {image.size[0]}x{image.size[1]} pixels")
    
    @pytest.mark.asyncio
    async def test_pdf_generation_with_aws_background(self):
        """Test PDF generation with AWS background template"""
        request = self.create_sample_request_with_aws_background()
        
        pdf_buffer = await self.service.generate_pdf(request)
        
        assert isinstance(pdf_buffer, io.BytesIO)
        assert pdf_buffer.tell() > 0
        
        # Check PDF header
        pdf_buffer.seek(0)
        header = pdf_buffer.read(4)
        assert header == b'%PDF'
        
        # PDF should be larger due to background image
        file_size = pdf_buffer.tell()
        print(f"PDF with AWS background size: {file_size:,} bytes")
        
        # Should be reasonable size (not too large due to optimization)
        assert file_size < 5 * 1024 * 1024  # Less than 5MB
    
    @pytest.mark.asyncio
    async def test_background_template_optimization(self):
        """Test background template optimization"""
        aws_url = "https://drm-file.fra1.digitaloceanspaces.com/invoice_watermark/user_id_2455_1665995537.jpg"
        
        # Create background template
        width, height = 595, 842  # A4 size in points
        background = self.image_processor.create_background_template(
            width, height, aws_url, opacity=0.1
        )
        
        assert background is not None
        assert background.size == (width, height)
        assert background.mode == 'RGB'
        
        print(f"Background template created: {background.size}")
    
    @pytest.mark.asyncio
    async def test_invalid_background_url_fallback(self):
        """Test fallback behavior with invalid background URL"""
        request = self.create_sample_request_with_aws_background()
        
        # Use invalid URL
        request.config.background_template = "https://invalid-url.com/nonexistent.jpg"
        
        # Should still generate PDF without background
        pdf_buffer = await self.service.generate_pdf(request)
        
        assert isinstance(pdf_buffer, io.BytesIO)
        assert pdf_buffer.tell() > 0
        
        # Check PDF header
        pdf_buffer.seek(0)
        header = pdf_buffer.read(4)
        assert header == b'%PDF'
        
        print("PDF generated successfully with invalid background URL (fallback)")
    
    @pytest.mark.asyncio
    async def test_different_cloud_storage_urls(self):
        """Test different cloud storage URL formats"""
        test_urls = [
            # DigitalOcean Spaces
            "https://drm-file.fra1.digitaloceanspaces.com/invoice_watermark/user_id_2455_1665995537.jpg",
            # AWS S3 format (example)
            # "https://my-bucket.s3.amazonaws.com/path/to/image.jpg",
            # Google Cloud Storage format (example)
            # "https://storage.googleapis.com/my-bucket/path/to/image.jpg",
        ]
        
        for url in test_urls:
            print(f"\nTesting URL: {url}")
            
            try:
                image = self.image_processor.load_image(url)
                if image:
                    print(f"✓ Successfully loaded: {image.size[0]}x{image.size[1]}")
                else:
                    print("✗ Failed to load image")
            except Exception as e:
                print(f"✗ Error loading image: {e}")
    
    def test_background_flowable_creation(self):
        """Test BackgroundFlowable creation with AWS URL"""
        from src.utils.image_processor import BackgroundFlowable
        
        aws_url = "https://drm-file.fra1.digitaloceanspaces.com/invoice_watermark/user_id_2455_1665995537.jpg"
        page_width, page_height = 595, 842  # A4 size
        
        flowable = BackgroundFlowable(
            self.image_processor,
            aws_url,
            page_width,
            page_height,
            opacity=0.1
        )
        
        assert flowable is not None
        assert flowable.background_source == aws_url
        assert flowable.page_width == page_width
        assert flowable.page_height == page_height
        assert flowable.opacity == 0.1
    
    @pytest.mark.asyncio
    async def test_performance_with_remote_background(self):
        """Test performance with remote background loading"""
        import time
        
        request = self.create_sample_request_with_aws_background()
        
        start_time = time.time()
        pdf_buffer = await self.service.generate_pdf(request)
        end_time = time.time()
        
        generation_time = end_time - start_time
        
        # Should complete within reasonable time (including network request)
        assert generation_time < 30.0  # 30 seconds max
        assert isinstance(pdf_buffer, io.BytesIO)
        assert pdf_buffer.tell() > 0
        
        print(f"PDF generation with remote background: {generation_time:.3f} seconds")
        print(f"PDF size: {pdf_buffer.tell():,} bytes")


@pytest.mark.integration
class TestRemoteBackgroundIntegration:
    """Integration tests for remote background functionality"""
    
    @pytest.mark.asyncio
    async def test_end_to_end_aws_background(self):
        """End-to-end test with AWS background template"""
        service = PDFGeneratorService()
        
        # Create request with AWS background
        request_data = {
            "type": "invoice",
            "document_number": "INT-TEST-001",
            "date": "2024-01-15",
            "company": {
                "name": "Integration Test Company",
                "address": "123 Test Street"
            },
            "billing_address": {
                "name": "Test Customer",
                "address": "456 Customer Street"
            },
            "products": [
                {
                    "name": "Test Product",
                    "sku": "TEST001",
                    "qty": 1,
                    "unit_price": 100.00,
                    "currency": "USD",
                    "total": 100.00
                }
            ],
            "totals": {
                "subtotal": 100.00,
                "tax": 10.00,
                "grand_total": 110.00,
                "currency": "USD"
            },
            "config": {
                "background_template": "https://drm-file.fra1.digitaloceanspaces.com/invoice_watermark/user_id_2455_1665995537.jpg",
                "watermark": "INTEGRATION TEST"
            }
        }
        
        # Convert to Pydantic model
        from src.models.document import PDFGenerationRequest
        request = PDFGenerationRequest(**request_data)
        
        # Generate PDF
        pdf_buffer = await service.generate_pdf(request)
        
        # Verify result
        assert isinstance(pdf_buffer, io.BytesIO)
        assert pdf_buffer.tell() > 0
        
        # Save for manual inspection
        with open("test_aws_background_integration.pdf", "wb") as f:
            pdf_buffer.seek(0)
            f.write(pdf_buffer.read())
        
        print("Integration test PDF saved as: test_aws_background_integration.pdf")
