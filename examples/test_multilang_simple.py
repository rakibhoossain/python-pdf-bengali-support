#!/usr/bin/env python3
"""
Simple test for multi-language text rendering
"""

import json
import requests

def test_multilang_simple():
    """Test simple multi-language invoice"""
    
    request = {
        "type": "invoice",
        "document_number": "MULTILANG-001",
        "date": "2024-01-15",
        "company": {
            "name": "Multi-Language Company (বহুভাষিক কোম্পানি / बहुभाषी कंपनी / شركة متعددة اللغات)",
            "address": "123 Unicode Street, Global City",
            "phone": "+1 234 567 8900",
            "email": "test@multilang.com"
        },
        "billing_address": {
            "name": "Customer Name (গ্রাহকের নাম / ग्राहक का नाम / اسم العميل)",
            "address": "456 Customer Avenue, Customer City",
            "country": "International"
        },
        "products": [
            {
                "name": "English Product - Premium Headphones",
                "description": "High-quality wireless headphones with noise cancellation",
                "sku": "ENG-001",
                "qty": 1,
                "unit_price": 199.99,
                "currency": "USD",
                "total": 199.99
            },
            {
                "name": "বাংলা পণ্য - প্রিমিয়াম হেডফোন",
                "description": "উচ্চ মানের ওয়্যারলেস হেডফোন যা শব্দ বাতিলকরণ সহ",
                "sku": "BEN-001", 
                "qty": 2,
                "unit_price": 150.00,
                "currency": "USD",
                "total": 300.00
            },
            {
                "name": "हिन्दी उत्पाद - प्रीमियम हेडफोन",
                "description": "उच्च गुणवत्ता वाले वायरलेस हेडफोन जो शोर रद्दीकरण के साथ",
                "sku": "HIN-001",
                "qty": 1,
                "unit_price": 175.00,
                "currency": "USD", 
                "total": 175.00
            },
            {
                "name": "منتج عربي - سماعات رأس متميزة",
                "description": "سماعات رأس لاسلكية عالية الجودة مع إلغاء الضوضاء",
                "sku": "ARA-001",
                "qty": 1,
                "unit_price": 225.00,
                "currency": "USD",
                "total": 225.00
            },
            {
                "name": "中文产品 - 高级耳机",
                "description": "高质量无线耳机，具有降噪功能",
                "sku": "CHN-001",
                "qty": 1,
                "unit_price": 189.99,
                "currency": "USD",
                "total": 189.99
            }
        ],
        "totals": {
            "subtotal": 1089.98,
            "tax": 108.99,
            "grand_total": 1198.97,
            "currency": "USD"
        },
        "config": {
            "page_size": "A4",
            "watermark": "MULTILANG TEST"
        }
    }
    
    # Save request
    with open("examples/test_multilang_request.json", "w", encoding="utf-8") as f:
        json.dump(request, f, indent=2, ensure_ascii=False)
    
    print("Testing multi-language PDF generation...")
    print("Languages: English, Bengali, Hindi, Arabic, Chinese")
    
    try:
        response = requests.post(
            "http://localhost:8000/api/pdf/generate",
            json=request,
            headers={"Content-Type": "application/json"},
            timeout=30
        )
        
        if response.status_code == 200:
            with open("examples/test_multilang.pdf", "wb") as f:
                f.write(response.content)
            
            print(f"✓ Multi-language PDF generated successfully!")
            print(f"  File size: {len(response.content):,} bytes")
            print(f"  Saved to: examples/test_multilang.pdf")
            print("  Check the PDF to verify proper rendering of:")
            print("    - Bengali: বাংলা পণ্য")
            print("    - Hindi: हिन्दी उत्पाद") 
            print("    - Arabic: منتج عربي")
            print("    - Chinese: 中文产品")
            
        else:
            print(f"✗ PDF generation failed: {response.status_code}")
            print(f"  Error: {response.text}")
            
    except Exception as e:
        print(f"✗ Request failed: {e}")

if __name__ == "__main__":
    test_multilang_simple()
