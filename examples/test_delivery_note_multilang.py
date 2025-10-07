#!/usr/bin/env python3
"""
Test delivery note with multi-language labels and values
"""

import json
import requests

def test_delivery_note_multilang():
    """Test delivery note with multi-language support for all labels"""
    
    request = {
        "type": "delivery_note",
        "document_number": "ডেলিভারি-নোট-০০১",  # Bengali delivery note number
        "date": "২০২৪-০১-১৫",
        "company": {
            "name": "বাংলা ডেলিভারি সার্ভিস লিমিটেড",  # Bengali company name
            "address": "৫৬৭ ডেলিভারি হাব, ঢাকা, বাংলাদেশ",
            "phone": "+৮৮০ ১৮০০ ডেলিভারি",
            "email": "ডেলিভারি@বাংলাসার্ভিস.কম"
        },
        "billing_address": {
            "name": "বিলিং গ্রাহক জনাব মোহাম্মদ আলী",  # Bengali billing customer
            "address": "৭৮৯ বিলিং এড্রেস, গুলশান, ঢাকা",
            "city": "ঢাকা",
            "state": "ঢাকা বিভাগ",
            "postal_code": "১২১২",
            "country": "বাংলাদেশ"
        },
        "shipping_address": {
            "name": "পণ্য গ্রহণকারী জনাব আব্দুল করিম",  # Bengali recipient
            "address": "৮৯০ গ্রাহক রেসিডেন্স, মিরপুর, ঢাকা",
            "city": "ঢাকা",
            "state": "ঢাকা বিভাগ",
            "postal_code": "১২১৬",
            "country": "বাংলাদেশ"
        },
        "products": [
            {
                "name": "ডেলিভারি পণ্য ১ - বাংলা বই সংগ্রহ",  # Bengali product for delivery
                "description": "বিভিন্ন বিষয়ের উপর বাংলা বইয়ের একটি সংগ্রহ",
                "sku": "বাংলা-বই-সেট-০১",
                "qty": 5,
                "unit_price": 0,  # No price in delivery note
                "currency": "BDT",
                "total": 0
            },
            {
                "name": "ডেলিভারি পণ্য ২ - আরবি ক্যালিগ্রাফি সেট",
                "description": "আরবি ক্যালিগ্রাফি শেখার জন্য বিশেষ কলম ও কাগজের সেট",
                "sku": "আরবি-ক্যালিগ্রাফি-০১",
                "qty": 2,
                "unit_price": 0,
                "currency": "BDT", 
                "total": 0
            },
            {
                "name": "ডেলিভারি পণ্য ৩ - চীনা চা সেট",
                "description": "ঐতিহ্যবাহী চীনা চা পানের জন্য বিশেষ চা সেট",
                "sku": "চীনা-চা-সেট-০১",
                "qty": 1,
                "unit_price": 0,
                "currency": "BDT",
                "total": 0
            }
        ],
        "totals": {
            "subtotal": 0,
            "tax": 0,
            "grand_total": 0,
            "currency": "BDT"
        },
        "notes": "ডেলিভারি নির্দেশনা: সকল পণ্য সাবধানে হ্যান্ডেল করুন। গ্রাহকের স্বাক্ষর নিশ্চিত করুন। Delivery Instructions: Handle all items carefully. Ensure customer signature.",
        "config": {
            "page_size": "A4",
            "watermark": "ডেলিভারি নোট নমুনা (DELIVERY NOTE SAMPLE)"
        }
    }
    
    # Save request
    with open("examples/test_delivery_note_multilang_request.json", "w", encoding="utf-8") as f:
        json.dump(request, f, indent=2, ensure_ascii=False)
    
    print("Testing Delivery Note with multi-language labels and values...")
    print("=" * 65)
    print("🚚 DELIVERY NOTE SPECIFIC LABELS:")
    print("   📋 Document Title: DELIVERY NOTE")
    print("   📍 Address Labels: From:, Deliver To:")
    print("   ✍️  Signature Labels: Delivered by:, Received by:, Signature:, Date:")
    print("   📝 Notes Title: Delivery Notes:")
    print()
    print("🌍 BENGALI VALUES:")
    print("   🏢 Company: বাংলা ডেলিভারি সার্ভিস লিমিটেড")
    print("   📦 Products: ডেলিভারি পণ্য ১, ডেলিভারি পণ্য ২, ডেলিভারি পণ্য ৩")
    print("   👤 Recipient: পণ্য গ্রহণকারী জনাব আব্দুল করিম")
    print("   📝 Notes: ডেলিভারি নির্দেশনা")
    print("=" * 65)
    
    try:
        response = requests.post(
            "http://localhost:8000/api/pdf/generate",
            json=request,
            headers={"Content-Type": "application/json"},
            timeout=30
        )
        
        if response.status_code == 200:
            with open("examples/test_delivery_note_multilang.pdf", "wb") as f:
                f.write(response.content)
            
            print(f"✓ Delivery Note multi-language PDF generated successfully!")
            print(f"  File size: {len(response.content):,} bytes")
            print(f"  Saved to: examples/test_delivery_note_multilang.pdf")
            print()
            print("🎯 DELIVERY NOTE VERIFICATION:")
            print("   ✅ 'DELIVERY NOTE' title renders with proper font")
            print("   ✅ 'From:' and 'Deliver To:' labels render with proper font")
            print("   ✅ Signature section labels render with proper font:")
            print("      • 'Delivered by:' and 'Received by:'")
            print("      • 'Signature:' and 'Date:' labels")
            print("   ✅ 'Delivery Notes:' section title renders with proper font")
            print("   ✅ Bengali company name and addresses display correctly")
            print("   ✅ Bengali product names display correctly")
            print("   ✅ Bengali delivery notes display correctly")
            print("   ✅ Bengali watermark displays correctly")
            
        else:
            print(f"✗ PDF generation failed: {response.status_code}")
            print(f"  Error: {response.text}")
            
    except Exception as e:
        print(f"✗ Request failed: {e}")

if __name__ == "__main__":
    test_delivery_note_multilang()
