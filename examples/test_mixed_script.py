#!/usr/bin/env python3
"""
Test mixed script rendering
"""

import json
import requests

def test_mixed_script():
    """Test mixed script text rendering"""
    
    request = {
        "type": "invoice",
        "document_number": "MIXED-SCRIPT-001",
        "date": "2024-01-15",
        "company": {
            "name": "Multi-Language Company",
            "address": "123 Unicode Street, Global City",
            "phone": "+1 234 567 8900",
            "email": "test@multilang.com"
        },
        "billing_address": {
            "name": "Customer Name",
            "address": "456 Customer Avenue, Customer City",
            "country": "International"
        },
        "products": [
            {
                "name": "Mixed Script Product - English العربية বাংলা हिन्दी 中文",
                "description": "This product demonstrates multi-language support including Arabic (العربية), Bengali (বাংলা), Hindi (हिन्दी), Chinese (中文), Greek (Ελληνικά), Russian (Русский), and Japanese (日本語)",
                "sku": "MIXED-001",
                "qty": 1,
                "unit_price": 199.99,
                "currency": "USD",
                "total": 199.99
            },
            {
                "name": "Arabic Product - منتج عربي",
                "description": "منتج عالي الجودة مع دعم اللغة العربية الكامل",
                "sku": "AR-001", 
                "qty": 1,
                "unit_price": 150.00,
                "currency": "USD",
                "total": 150.00
            },
            {
                "name": "Bengali Product - বাংলা পণ্য",
                "description": "উচ্চ মানের পণ্য যা সম্পূর্ণ বাংলা ভাষা সমর্থন করে",
                "sku": "BN-001",
                "qty": 1,
                "unit_price": 175.00,
                "currency": "USD", 
                "total": 175.00
            },
            {
                "name": "Hindi Product - हिन्दी उत्पाद",
                "description": "उच्च गुणवत्ता वाला उत्पाद जो पूर्ण हिन्दी भाषा समर्थन प्रदान करता है",
                "sku": "HI-001",
                "qty": 1,
                "unit_price": 225.00,
                "currency": "USD",
                "total": 225.00
            },
            {
                "name": "Chinese Product - 中文产品",
                "description": "高质量产品，提供完整的中文语言支持",
                "sku": "ZH-001",
                "qty": 1,
                "unit_price": 189.99,
                "currency": "USD",
                "total": 189.99
            }
        ],
        "totals": {
            "subtotal": 939.98,
            "tax": 93.99,
            "grand_total": 1033.97,
            "currency": "USD"
        },
        "config": {
            "page_size": "A4",
            "watermark": "MULTILINGUAL TEST"
        }
    }
    
    # Save request
    with open("examples/test_mixed_script_request.json", "w", encoding="utf-8") as f:
        json.dump(request, f, indent=2, ensure_ascii=False)
    
    print("Testing mixed script text rendering...")
    print("Testing: English, Arabic, Bengali, Hindi, Chinese, Greek, Russian, Japanese")
    
    try:
        response = requests.post(
            "http://localhost:8000/api/pdf/generate",
            json=request,
            headers={"Content-Type": "application/json"},
            timeout=30
        )
        
        if response.status_code == 200:
            with open("examples/test_mixed_script.pdf", "wb") as f:
                f.write(response.content)
            
            print(f"✓ Mixed script PDF generated successfully!")
            print(f"  File size: {len(response.content):,} bytes")
            print(f"  Saved to: examples/test_mixed_script.pdf")
            print("  Check the PDF to verify proper rendering of:")
            print("    - Mixed scripts in same line: English العربية বাংলা हिन्दी 中文")
            print("    - Arabic: العربية")
            print("    - Bengali: বাংলা")
            print("    - Hindi: हिन्दी") 
            print("    - Chinese: 中文")
            print("    - Greek: Ελληνικά")
            print("    - Russian: Русский")
            print("    - Japanese: 日本語")
            
        else:
            print(f"✗ PDF generation failed: {response.status_code}")
            print(f"  Error: {response.text}")
            
    except Exception as e:
        print(f"✗ Request failed: {e}")

if __name__ == "__main__":
    test_mixed_script()
