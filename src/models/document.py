"""
Pydantic models for PDF document generation requests and responses
"""

from typing import List, Optional, Dict, Any, Literal
from pydantic import BaseModel, Field, validator
from decimal import Decimal


class PageMargin(BaseModel):
    """Page margin configuration"""
    top: int = Field(default=20, ge=0, le=100, description="Top margin in mm")
    bottom: int = Field(default=30, ge=0, le=100, description="Bottom margin in mm")
    left: int = Field(default=25, ge=0, le=100, description="Left margin in mm")
    right: int = Field(default=25, ge=0, le=100, description="Right margin in mm")


class DocumentConfig(BaseModel):
    """Document configuration settings"""
    page_margin: Optional[PageMargin] = Field(default_factory=PageMargin)
    background_template: Optional[str] = Field(None, description="URL to background image (supports AWS S3, DigitalOcean Spaces, etc.)")
    watermark: Optional[str] = Field(None, description="Watermark text")
    page_size: str = Field(default="A4", description="Page size (A4, Letter, etc.)")
    font_size: int = Field(default=10, ge=6, le=20, description="Base font size")


class Address(BaseModel):
    """Address information"""
    name: str = Field(..., min_length=1, max_length=200)
    address: str = Field(..., min_length=1, max_length=500)
    city: Optional[str] = Field(None, max_length=100)
    state: Optional[str] = Field(None, max_length=100)
    postal_code: Optional[str] = Field(None, max_length=20)
    country: Optional[str] = Field(None, max_length=100)
    phone: Optional[str] = Field(None, max_length=50)
    email: Optional[str] = Field(None, max_length=100)


class Company(Address):
    """Company information extending Address"""
    logo: Optional[str] = Field(None, description="Company logo URL or base64")
    tax_id: Optional[str] = Field(None, max_length=50)
    registration_number: Optional[str] = Field(None, max_length=50)


class Product(BaseModel):
    """Product line item"""
    name: str = Field(..., min_length=1, max_length=300)
    sku: Optional[str] = Field(None, max_length=100)
    description: Optional[str] = Field(None, max_length=500)
    qty: Decimal = Field(..., gt=0, description="Quantity")
    unit_price: Decimal = Field(..., ge=0, description="Unit price")
    currency: str = Field(..., min_length=3, max_length=3, description="Currency code (ISO 4217)")
    total: Decimal = Field(..., ge=0, description="Line total")
    image_url: Optional[str] = Field(None, description="Product image URL")
    
    @validator('total')
    def validate_total(cls, v, values):
        """Validate that total equals qty * unit_price"""
        if 'qty' in values and 'unit_price' in values:
            expected_total = values['qty'] * values['unit_price']
            if abs(v - expected_total) > Decimal('0.01'):
                raise ValueError('Total must equal qty * unit_price')
        return v


class DocumentTotals(BaseModel):
    """Document totals"""
    subtotal: Decimal = Field(..., ge=0)
    tax: Decimal = Field(default=Decimal('0'), ge=0)
    discount: Decimal = Field(default=Decimal('0'), ge=0)
    shipping: Decimal = Field(default=Decimal('0'), ge=0)
    grand_total: Decimal = Field(..., ge=0)
    currency: str = Field(..., min_length=3, max_length=3)


class PDFGenerationRequest(BaseModel):
    """Main PDF generation request model"""
    type: Literal["invoice", "credit_note", "delivery_note"] = Field(..., description="Document type")
    document_number: Optional[str] = Field(None, max_length=50, description="Document number")
    date: Optional[str] = Field(None, description="Document date (ISO format)")
    due_date: Optional[str] = Field(None, description="Due date (ISO format)")
    
    # Parties
    company: Company = Field(..., description="Company information")
    billing_address: Address = Field(..., description="Billing address")
    shipping_address: Optional[Address] = Field(None, description="Shipping address")
    
    # Content
    products: List[Product] = Field(..., min_items=1, max_items=1000, description="Product line items")
    totals: DocumentTotals = Field(..., description="Document totals")
    
    # Configuration
    config: Optional[DocumentConfig] = Field(default_factory=DocumentConfig, description="Document configuration")
    
    # Additional fields
    notes: Optional[str] = Field(None, max_length=1000, description="Additional notes")
    terms: Optional[str] = Field(None, max_length=1000, description="Terms and conditions")
    locale: str = Field(default="en_US", description="Locale for formatting")


class PDFGenerationResponse(BaseModel):
    """PDF generation response"""
    success: bool
    message: str
    filename: Optional[str] = None
    size_bytes: Optional[int] = None
    generation_time_ms: Optional[int] = None
