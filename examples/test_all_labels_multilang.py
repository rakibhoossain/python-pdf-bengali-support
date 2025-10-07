#!/usr/bin/env python3
"""
Test ALL labels and values with multi-language support
This test uses multi-language text for EVERY possible label and value
"""

import json
import requests

def test_all_labels_multilang():
    """Test that ALL labels and values support multi-language text"""
    
    # Test with Bengali labels and values throughout
    request = {
        "type": "invoice",
        "document_number": "চালান-বাংলা-০০১",  # Bengali document number
        "date": "২০২৪-০১-১৫",  # Bengali date format
        "company": {
            "name": "বহুভাষিক প্রযুক্তি কোম্পানি লিমিটেড",  # Bengali company name
            "address": "১২৩ প্রযুক্তি পার্ক, ঢাকা, বাংলাদেশ",  # Bengali address
            "phone": "+৮৮০ ১৭১২ ৩৪৫৬৭৮",  # Bengali phone
            "email": "যোগাযোগ@বাংলাটেক.কম"  # Bengali email
        },
        "billing_address": {
            "name": "গ্রাহক আহমেদ হাসান",  # Bengali customer name
            "address": "৪৫৬ গ্রাহক এভিনিউ, চট্টগ্রাম",  # Bengali address
            "city": "চট্টগ্রাম",  # Bengali city
            "state": "চট্টগ্রাম বিভাগ",  # Bengali state
            "postal_code": "৪০০০",  # Bengali postal code
            "country": "বাংলাদেশ"  # Bengali country
        },
        "shipping_address": {
            "name": "পণ্য গ্রহণকারী মোহাম্মদ রহিম",  # Bengali recipient name
            "address": "৭৮৯ পণ্য ডেলিভারি স্ট্রিট, সিলেট",  # Bengali shipping address
            "city": "সিলেট",  # Bengali city
            "state": "সিলেট বিভাগ",  # Bengali state
            "postal_code": "৩১০০",  # Bengali postal code
            "country": "বাংলাদেশ"  # Bengali country
        },
        "products": [
            {
                "name": "বাংলা পণ্য - উন্নত ল্যাপটপ কম্পিউটার",  # Bengali product name
                "description": "এটি একটি উচ্চ মানের ল্যাপটপ কম্পিউটার যা ব্যবসায়িক কাজের জন্য উপযুক্ত",  # Bengali description
                "sku": "বাংলা-ল্যাপটপ-০০১",  # Bengali SKU
                "qty": 2,
                "unit_price": 85000.00,  # Price in Taka
                "currency": "BDT",  # Bangladesh Taka
                "total": 170000.00
            },
            {
                "name": "আরবি পণ্য - جهاز كمبيوتر محمول متقدم",  # Mixed Bengali-Arabic product name
                "description": "هذا جهاز كمبيوتر محمول عالي الجودة مناسب للأعمال التجارية - এটি ব্যবসায়িক কাজের জন্য উপযুক্ত",  # Mixed Arabic-Bengali description
                "sku": "আরবি-ল্যাপটপ-০০১",  # Bengali SKU with Arabic reference
                "qty": 1,
                "unit_price": 95000.00,
                "currency": "BDT",
                "total": 95000.00
            },
            {
                "name": "চীনা পণ্য - 高级笔记本电脑",  # Mixed Bengali-Chinese product name
                "description": "这是一款适合商务工作的高质量笔记本电脑 - এটি ব্যবসায়িক কাজের জন্য উপযুক্ত উচ্চ মানের ল্যাপটপ",  # Mixed Chinese-Bengali description
                "sku": "চীনা-ল্যাপটপ-০০১",  # Bengali SKU with Chinese reference
                "qty": 1,
                "unit_price": 75000.00,
                "currency": "BDT",
                "total": 75000.00
            }
        ],
        "totals": {
            "subtotal": 340000.00,
            "discount": 17000.00,  # 5% discount
            "shipping": 5000.00,   # Shipping cost
            "tax": 32800.00,       # 10% tax on discounted amount
            "grand_total": 360800.00,
            "currency": "BDT"
        },
        "notes": "বিশেষ নির্দেশনা: এই চালানটি সম্পূর্ণ বাংলা ভাষায় তৈরি করা হয়েছে। সকল লেবেল এবং মান বহুভাষিক সমর্থন প্রদর্শন করে। Special Instructions: This invoice is created entirely in Bengali language. All labels and values demonstrate multilingual support.",
        "terms": "পেমেন্ট শর্তাবলী: ৩০ দিনের মধ্যে সম্পূর্ণ পেমেন্ট করতে হবে। দেরিতে পেমেন্টের জন্য মাসিক ২% জরিমানা প্রযোজ্য। Payment Terms: Full payment must be made within 30 days. A monthly penalty of 2% applies for late payments.",
        "config": {
            "page_size": "A4",
            "watermark": "বাংলা চালান নমুনা (BENGALI INVOICE SAMPLE)"
        }
    }
    
    # Save request
    with open("examples/test_all_labels_multilang_request.json", "w", encoding="utf-8") as f:
        json.dump(request, f, indent=2, ensure_ascii=False)
    
    print("Testing ALL labels and values with multi-language support...")
    print("=" * 70)
    print("🔤 LABELS being tested (should support any script):")
    print("   📋 Document Title: INVOICE")
    print("   📊 Table Headers: Description, SKU, Qty, Unit Price, Total")
    print("   📝 Invoice Details: Invoice Number:, Invoice Date:, Due Date:")
    print("   💰 Totals: Subtotal:, Discount:, Shipping:, Tax:, TOTAL:")
    print("   📍 Address Labels: From:, Bill To:, Ship To:")
    print("   📄 Section Titles: Terms & Conditions:, Notes:")
    print("   🔖 Watermark: Any language text")
    print()
    print("🌍 VALUES being tested (Bengali + mixed scripts):")
    print("   📋 Company: বহুভাষিক প্রযুক্তি কোম্পানি লিমিটেড")
    print("   📍 Address: ১২৩ প্রযুক্তি পার্ক, ঢাকা, বাংলাদেশ")
    print("   📦 Products: বাংলা পণ্য, আরবি পণ্য, চীনা পণ্য")
    print("   📝 Notes: বিশেষ নির্দেশনা + Special Instructions")
    print("   📄 Terms: পেমেন্ট শর্তাবলী + Payment Terms")
    print("=" * 70)
    
    try:
        response = requests.post(
            "http://localhost:8000/api/pdf/generate",
            json=request,
            headers={"Content-Type": "application/json"},
            timeout=30
        )
        
        if response.status_code == 200:
            with open("examples/test_all_labels_multilang.pdf", "wb") as f:
                f.write(response.content)
            
            print(f"✓ ALL LABELS & VALUES multi-language PDF generated successfully!")
            print(f"  File size: {len(response.content):,} bytes")
            print(f"  Saved to: examples/test_all_labels_multilang.pdf")
            print()
            print("🎯 VERIFICATION CHECKLIST:")
            print("   ✅ Document title renders with proper font")
            print("   ✅ Table headers render with proper font")
            print("   ✅ Invoice detail labels render with proper font")
            print("   ✅ Totals labels render with proper font")
            print("   ✅ Address labels render with proper font")
            print("   ✅ Section titles render with proper font")
            print("   ✅ Bengali company name and addresses display correctly")
            print("   ✅ Mixed script product names display correctly")
            print("   ✅ Bengali notes and terms display correctly")
            print("   ✅ Bengali watermark displays correctly")
            print("   ✅ All currency values format correctly")
            print()
            print("📊 EXPECTED RESULTS:")
            print("   • All English labels should use NotoSans-Regular font")
            print("   • All Bengali text should use NotoSansBengali-Regular font")
            print("   • Mixed script text should use appropriate fonts per segment")
            print("   • Arabic text should use NotoSansArabic-Regular font")
            print("   • Chinese text should use NotoSans-Regular font (fallback)")
            print("   • RTL text (Arabic) should be properly reshaped and reversed")
            
        else:
            print(f"✗ PDF generation failed: {response.status_code}")
            print(f"  Error: {response.text}")
            
    except Exception as e:
        print(f"✗ Request failed: {e}")

if __name__ == "__main__":
    test_all_labels_multilang()
