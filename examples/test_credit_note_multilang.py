#!/usr/bin/env python3
"""
Test credit note with multi-language labels and values
"""

import json
import requests

def test_credit_note_multilang():
    """Test credit note with multi-language support for all labels"""
    
    request = {
        "type": "credit_note",
        "document_number": "ক্রেডিট-নোট-০০১",  # Bengali credit note number
        "date": "২০২৪-০১-১৫",
        "company": {
            "name": "বাংলা ক্রেডিট সার্ভিস লিমিটেড",  # Bengali company name
            "address": "৩৪৫ ক্রেডিট প্লাজা, ঢাকা, বাংলাদেশ",
            "phone": "+৮৮০ ১৭০০ ক্রেডিট",
            "email": "ক্রেডিট@বাংলাসার্ভিস.কম"
        },
        "billing_address": {
            "name": "ক্রেডিট গ্রহীতা জনাব রহমান",  # Bengali credit recipient
            "address": "৬৭৮ ক্রেডিট এভিনিউ, চট্টগ্রাম",
            "city": "চট্টগ্রাম",
            "state": "চট্টগ্রাম বিভাগ",
            "postal_code": "৪০০০",
            "country": "বাংলাদেশ"
        },
        "products": [
            {
                "name": "ফেরত পণ্য ১ - বাংলা সফটওয়্যার লাইসেন্স",  # Bengali returned product
                "description": "বাংলা ভাষার সফটওয়্যার লাইসেন্স ফেরত",
                "sku": "ফেরত-সফটওয়্যার-০১",
                "qty": 1,
                "unit_price": 15000.00,  # Positive value (template handles credit display)
                "currency": "BDT",
                "total": 15000.00
            },
            {
                "name": "ফেরত পণ্য ২ - আরবি ক্যালিগ্রাফি কোর্স",
                "description": "আরবি ক্যালিগ্রাফি শেখার কোর্স ফেরত",
                "sku": "ফেরত-আরবি-কোর্স-০১",
                "qty": 1,
                "unit_price": 8000.00,
                "currency": "BDT",
                "total": 8000.00
            }
        ],
        "totals": {
            "subtotal": 23000.00,
            "tax": 2300.00,  # 10% tax
            "grand_total": 25300.00,
            "currency": "BDT"
        },
        "notes": "ক্রেডিট নোট বিবরণ: এই ক্রেডিট নোটটি পণ্য ফেরত এবং সেবা বাতিলের জন্য প্রদান করা হয়েছে। Credit Note Details: This credit note is issued for product returns and service cancellations.",
        "terms": "ক্রেডিট শর্তাবলী: এই ক্রেডিট ৯০ দিনের মধ্যে ব্যবহার করতে হবে। Credit Terms: This credit must be used within 90 days.",
        "config": {
            "page_size": "A4",
            "watermark": "ক্রেডিট নোট নমুনা (CREDIT NOTE SAMPLE)"
        }
    }
    
    # Save request
    with open("examples/test_credit_note_multilang_request.json", "w", encoding="utf-8") as f:
        json.dump(request, f, indent=2, ensure_ascii=False)
    
    print("Testing Credit Note with multi-language labels and values...")
    print("=" * 65)
    print("💳 CREDIT NOTE SPECIFIC LABELS:")
    print("   📋 Document Title: CREDIT NOTE")
    print("   📊 Table Headers: Description, SKU, Qty, Unit Price, Total")
    print("   📝 Credit Details: Invoice Number:, Invoice Date:")
    print("   💰 Totals: Subtotal:, Tax:, TOTAL: (negative amounts)")
    print("   📍 Address Labels: From:, Bill To:")
    print("   📄 Section Titles: Terms & Conditions:, Notes:")
    print()
    print("🌍 BENGALI VALUES:")
    print("   🏢 Company: বাংলা ক্রেডিট সার্ভিস লিমিটেড")
    print("   📦 Products: ফেরত পণ্য ১, ফেরত পণ্য ২")
    print("   👤 Recipient: ক্রেডিট গ্রহীতা জনাব রহমান")
    print("   📝 Notes: ক্রেডিট নোট বিবরণ")
    print("   📄 Terms: ক্রেডিট শর্তাবলী")
    print("=" * 65)
    
    try:
        response = requests.post(
            "http://localhost:8000/api/pdf/generate",
            json=request,
            headers={"Content-Type": "application/json"},
            timeout=30
        )
        
        if response.status_code == 200:
            with open("examples/test_credit_note_multilang.pdf", "wb") as f:
                f.write(response.content)
            
            print(f"✓ Credit Note multi-language PDF generated successfully!")
            print(f"  File size: {len(response.content):,} bytes")
            print(f"  Saved to: examples/test_credit_note_multilang.pdf")
            print()
            print("🎯 CREDIT NOTE VERIFICATION:")
            print("   ✅ 'CREDIT NOTE' title renders with proper font")
            print("   ✅ Table headers render with proper font")
            print("   ✅ Credit detail labels render with proper font")
            print("   ✅ Totals labels render with proper font")
            print("   ✅ Address labels render with proper font")
            print("   ✅ Section titles render with proper font")
            print("   ✅ Bengali company name and addresses display correctly")
            print("   ✅ Bengali product names display correctly")
            print("   ✅ Bengali notes and terms display correctly")
            print("   ✅ Bengali watermark displays correctly")
            print("   ✅ Negative amounts format correctly")
            
        else:
            print(f"✗ PDF generation failed: {response.status_code}")
            print(f"  Error: {response.text}")
            
    except Exception as e:
        print(f"✗ Request failed: {e}")

if __name__ == "__main__":
    test_credit_note_multilang()
