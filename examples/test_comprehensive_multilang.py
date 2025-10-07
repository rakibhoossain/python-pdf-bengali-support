#!/usr/bin/env python3
"""
Comprehensive test for multi-language support across all PDF sections
"""

import json
import requests

def test_comprehensive_multilang():
    """Test multi-language text in all sections of the PDF"""
    
    request = {
        "type": "invoice",
        "document_number": "INV-বাংলা-001",
        "date": "2024-01-15",
        "company": {
            "name": "বহুভাষিক কোম্পানি (Multilingual Company)",
            "address": "১২৩ ইউনিকোড স্ট্রিট, গ্লোবাল সিটি (123 Unicode Street, Global City)",
            "phone": "+১ ২৩৪ ৫৬৭ ৮৯০০",
            "email": "test@বাংলা.com"
        },
        "billing_address": {
            "name": "গ্রাহক নাম (Customer Name)",
            "address": "৪৫৬ গ্রাহক এভিনিউ, গ্রাহক শহর (456 Customer Avenue, Customer City)",
            "country": "বাংলাদেশ (Bangladesh)"
        },
        "products": [
            {
                "name": "বাংলা পণ্য - প্রিমিয়াম হেডফোন (Bengali Product - Premium Headphones)",
                "description": "উচ্চ মানের ওয়্যারলেস হেডফোন যা শব্দ বাতিলকরণ সহ (High quality wireless headphones with noise cancellation)",
                "sku": "BN-001",
                "qty": 2,
                "unit_price": 150.00,
                "currency": "USD",
                "total": 300.00
            },
            {
                "name": "আরবি পণ্য - منتج عربي متميز (Arabic Product - Premium Product)",
                "description": "منتج عالي الجودة مع دعم اللغة العربية الكامل (High quality product with full Arabic language support)",
                "sku": "AR-001",
                "qty": 1,
                "unit_price": 175.00,
                "currency": "USD",
                "total": 175.00
            },
            {
                "name": "হিন্দি পণ্য - हिन्दी उत्पाद (Hindi Product)",
                "description": "उच्च गुणवत्ता वाला उत्पाद जो पूर्ण हिन्दी भाषा समर्थन प्रदान करता है (High quality product with full Hindi language support)",
                "sku": "HI-001",
                "qty": 1,
                "unit_price": 225.00,
                "currency": "USD",
                "total": 225.00
            },
            {
                "name": "চীনা পণ্য - 中文产品 (Chinese Product)",
                "description": "高质量产品，提供完整的中文语言支持 (High quality product with full Chinese language support)",
                "sku": "ZH-001",
                "qty": 1,
                "unit_price": 189.99,
                "currency": "USD",
                "total": 189.99
            },
            {
                "name": "গ্রিক পণ্য - Ελληνικό προϊόν (Greek Product)",
                "description": "Προϊόν υψηλής ποιότητας με πλήρη υποστήριξη ελληνικής γλώσσας (High quality product with full Greek language support)",
                "sku": "GR-001",
                "qty": 1,
                "unit_price": 199.99,
                "currency": "USD",
                "total": 199.99
            }
        ],
        "totals": {
            "subtotal": 1089.98,
            "tax": 108.99,
            "grand_total": 1198.97,
            "currency": "USD"
        },
        "notes": "বিশেষ নোট: এই চালানটি বহুভাষিক সমর্থন প্রদর্শন করে। Special Note: This invoice demonstrates multilingual support.",
        "terms": "পেমেন্ট শর্তাবলী: ৩০ দিনের মধ্যে পেমেন্ট করুন। Payment Terms: Payment due within 30 days.",
        "config": {
            "page_size": "A4",
            "watermark": "বহুভাষিক পরীক্ষা (MULTILINGUAL TEST)"
        }
    }
    
    # Save request
    with open("examples/test_comprehensive_multilang_request.json", "w", encoding="utf-8") as f:
        json.dump(request, f, indent=2, ensure_ascii=False)
    
    print("Testing comprehensive multi-language support...")
    print("Languages tested: Bengali, Arabic, Hindi, Chinese, Greek, English")
    print("Sections tested: Company info, addresses, product names, descriptions, notes, terms, watermark")
    
    try:
        response = requests.post(
            "http://localhost:8000/api/pdf/generate",
            json=request,
            headers={"Content-Type": "application/json"},
            timeout=30
        )
        
        if response.status_code == 200:
            with open("examples/test_comprehensive_multilang.pdf", "wb") as f:
                f.write(response.content)
            
            print(f"✓ Comprehensive multi-language PDF generated successfully!")
            print(f"  File size: {len(response.content):,} bytes")
            print(f"  Saved to: examples/test_comprehensive_multilang.pdf")
            print()
            print("Check the PDF to verify proper rendering in ALL sections:")
            print("  📋 Headers:")
            print("    - Company name: বহুভাষিক কোম্পানি (Multilingual Company)")
            print("    - Document number: INV-বাংলা-001")
            print("  📍 Addresses:")
            print("    - Company address: ১২৩ ইউনিকোড স্ট্রিট, গ্লোবাল সিটি")
            print("    - Customer name: গ্রাহক নাম (Customer Name)")
            print("  📦 Products:")
            print("    - Bengali: বাংলা পণ্য - প্রিমিয়াম হেডফোন")
            print("    - Arabic: আরবি পণ্য - منتج عربي متميز")
            print("    - Hindi: হিন্দি পণ্য - हिन्दी उत्पाद")
            print("    - Chinese: চীনা পণ্য - 中文产品")
            print("    - Greek: গ্রিক পণ্য - Ελληνικό προϊόν")
            print("  📝 Footer:")
            print("    - Notes: বিশেষ নোট: এই চালানটি বহুভাষিক সমর্থন প্রদর্শন করে")
            print("    - Terms: পেমেন্ট শর্তাবলী: ৩০ দিনের মধ্যে পেমেন্ট করুন")
            print("  🔖 Watermark:")
            print("    - বহুভাষিক পরীক্ষা (MULTILINGUAL TEST)")
            
        else:
            print(f"✗ PDF generation failed: {response.status_code}")
            print(f"  Error: {response.text}")
            
    except Exception as e:
        print(f"✗ Request failed: {e}")

if __name__ == "__main__":
    test_comprehensive_multilang()
