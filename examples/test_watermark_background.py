#!/usr/bin/env python3
"""
Test watermark and background on every page
"""

import json
import requests

def test_watermark_background():
    """Test watermark and background on multi-page document"""
    
    # Create a large request to force multiple pages
    products = []
    for i in range(50):
        products.append({
            "name": f"Product {i+1} - Multi-language test (বাংলা পণ্য {i+1} / हिन्दी उत्पाद {i+1} / منتج عربي {i+1})",
            "description": f"Detailed description for product {i+1} with multi-language support. This is a longer description to test text wrapping and page breaks. বিস্তারিত বিবরণ {i+1}। विस्तृत विवरण {i+1}। وصف مفصل {i+1}.",
            "sku": f"MULTI-{i+1:03d}",
            "qty": (i % 5) + 1,
            "unit_price": 100.00 + (i * 10),
            "currency": "USD",
            "total": (100.00 + (i * 10)) * ((i % 5) + 1)
        })
    
    request = {
        "type": "invoice",
        "document_number": "WATERMARK-BG-001",
        "date": "2024-01-15",
        "company": {
            "name": "Test Company with Background & Watermark",
            "address": "123 Test Street, Test City, TC 12345",
            "phone": "+1 234 567 8900",
            "email": "test@company.com"
        },
        "billing_address": {
            "name": "Customer Name",
            "address": "456 Customer Avenue, Customer City, CC 67890",
            "country": "Test Country"
        },
        "products": products,
        "totals": {
            "subtotal": sum(p["total"] for p in products),
            "tax": sum(p["total"] for p in products) * 0.1,
            "grand_total": sum(p["total"] for p in products) * 1.1,
            "currency": "USD"
        },
        "config": {
            "page_size": "A4",
            "background_template": "https://drm-file.fra1.digitaloceanspaces.com/invoice_watermark/user_id_2455_1665995537.jpg",
            "watermark": "CONFIDENTIAL"
        }
    }
    
    # Save request
    with open("examples/test_watermark_bg_request.json", "w", encoding="utf-8") as f:
        json.dump(request, f, indent=2, ensure_ascii=False)
    
    print("Testing watermark and background on multi-page PDF...")
    print(f"Products: {len(products)}")
    print(f"Total amount: ${request['totals']['grand_total']:,.2f}")
    
    try:
        response = requests.post(
            "http://localhost:8000/api/pdf/generate",
            json=request,
            headers={"Content-Type": "application/json"},
            timeout=60
        )
        
        if response.status_code == 200:
            with open("examples/test_watermark_bg.pdf", "wb") as f:
                f.write(response.content)
            
            print(f"✓ Multi-page PDF with watermark & background generated successfully!")
            print(f"  File size: {len(response.content):,} bytes")
            print(f"  Saved to: examples/test_watermark_bg.pdf")
            print("  Check the PDF to verify:")
            print("    - Background image appears on every page")
            print("    - Watermark 'CONFIDENTIAL' appears on every page")
            print("    - Multi-language text renders correctly")
            print("    - Auto page breaks work properly")
            
        else:
            print(f"✗ PDF generation failed: {response.status_code}")
            print(f"  Error: {response.text}")
            
    except Exception as e:
        print(f"✗ Request failed: {e}")

if __name__ == "__main__":
    test_watermark_background()
