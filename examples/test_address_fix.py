#!/usr/bin/env python3
"""
Test the address formatting fix for multi-language support
"""

import json
import requests

def test_address_fix():
    """Test that addresses now render with proper multi-language fonts"""
    
    # Create a test with Bengali text in ALL address fields
    request = {
        "type": "invoice",
        "document_number": "ঠিকানা-পরীক্ষা-০০১",
        "date": "২০২৪-০১-১৫",
        "company": {
            "name": "বাংলা কোম্পানি লিমিটেড",  # Bengali company name
            "address": "১২৩ বাংলা স্ট্রিট, ঢাকা",  # Bengali address
            "city": "ঢাকা",  # Bengali city
            "state": "ঢাকা বিভাগ",  # Bengali state
            "postal_code": "১০০০",  # Bengali postal code
            "country": "বাংলাদেশ",  # Bengali country
            "phone": "+৮৮০ ১৭১২ বাংলা",  # Bengali phone
            "email": "যোগাযোগ@বাংলাকোম্পানি.কম"  # Bengali email
        },
        "billing_address": {
            "name": "বিলিং গ্রাহক জনাব আহমেদ",  # Bengali billing name
            "address": "৪৫৬ বিলিং এভিনিউ",  # Bengali billing address
            "city": "চট্টগ্রাম",  # Bengali city
            "state": "চট্টগ্রাম বিভাগ",  # Bengali state
            "postal_code": "৪০০০",  # Bengali postal code
            "country": "বাংলাদেশ"  # Bengali country
        },
        "shipping_address": {
            "name": "শিপিং গ্রাহক জনাব রহিম",  # Bengali shipping name
            "address": "৭৮৯ শিপিং স্ট্রিট",  # Bengali shipping address
            "city": "সিলেট",  # Bengali city
            "state": "সিলেট বিভাগ",  # Bengali state
            "postal_code": "৩১০০",  # Bengali postal code
            "country": "বাংলাদেশ"  # Bengali country
        },
        "products": [
            {
                "name": "পণ্য ১ - বাংলা পণ্য",
                "description": "এটি একটি বাংলা পণ্যের বিবরণ",
                "sku": "বাংলা-০০১",
                "qty": 1,
                "unit_price": 1000.00,
                "currency": "BDT",
                "total": 1000.00
            }
        ],
        "totals": {
            "subtotal": 1000.00,
            "tax": 100.00,
            "grand_total": 1100.00,
            "currency": "BDT"
        },
        "notes": "ঠিকানা পরীক্ষা: এই চালানে সকল ঠিকানা বাংলায় লেখা। Address Test: All addresses in this invoice are written in Bengali.",
        "config": {
            "page_size": "A4",
            "watermark": "ঠিকানা পরীক্ষা (ADDRESS TEST)"
        }
    }
    
    print("Testing Address Multi-Language Fix...")
    print("=" * 50)
    print("🏢 COMPANY ADDRESS (Bengali):")
    print(f"   Name: {request['company']['name']}")
    print(f"   Address: {request['company']['address']}")
    print(f"   City: {request['company']['city']}")
    print(f"   Phone: {request['company']['phone']}")
    print(f"   Email: {request['company']['email']}")
    print()
    print("📍 BILLING ADDRESS (Bengali):")
    print(f"   Name: {request['billing_address']['name']}")
    print(f"   Address: {request['billing_address']['address']}")
    print(f"   City: {request['billing_address']['city']}")
    print()
    print("🚚 SHIPPING ADDRESS (Bengali):")
    print(f"   Name: {request['shipping_address']['name']}")
    print(f"   Address: {request['shipping_address']['address']}")
    print(f"   City: {request['shipping_address']['city']}")
    print("=" * 50)
    
    try:
        response = requests.post(
            "http://localhost:8000/api/pdf/generate",
            json=request,
            headers={"Content-Type": "application/json"},
            timeout=30
        )
        
        if response.status_code == 200:
            with open("test_address_fix.pdf", "wb") as f:
                f.write(response.content)
            
            print(f"✓ Address Fix PDF generated successfully!")
            print(f"  File size: {len(response.content):,} bytes")
            print(f"  Saved to: test_address_fix.pdf")
            print()
            print("🎯 EXPECTED RESULTS:")
            print("   ✅ Company name should display in Bengali font")
            print("   ✅ Company address should display in Bengali font")
            print("   ✅ Billing address should display in Bengali font")
            print("   ✅ Shipping address should display in Bengali font")
            print("   ✅ All Bengali text should be clearly readable")
            print("   ✅ No empty spaces or garbled characters")
            print()
            print("🔍 VERIFICATION:")
            print("   • Open test_address_fix.pdf")
            print("   • Check 'From:', 'Bill To:', 'Ship To:' sections")
            print("   • Verify all Bengali text renders correctly")
            print("   • Compare with previous broken version")
            
        else:
            print(f"✗ PDF generation failed: {response.status_code}")
            print(f"  Error: {response.text}")
            
    except Exception as e:
        print(f"✗ Request failed: {e}")

if __name__ == "__main__":
    test_address_fix()
