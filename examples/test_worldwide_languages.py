#!/usr/bin/env python3
"""
Test worldwide language support - render all languages from instruction.text
"""

import json
import requests

def test_worldwide_languages():
    """Test PDF generation with all worldwide languages"""
    
    # All languages from instruction.text
    test_languages = [
        "আব্দুল করিম",
        "English — Hello world!",
        "Deutsch — Grüße für München, Straße",
        "Français — Été, façade, cœur",
        "Español — Próximo, acción, niño",
        "Português — Informação, São Paulo",
        "Italiano — Perché, città, caffè",
        "Polski — Zażółć gęślą jaźń",
        "Nederlands — één, twee, drie",
        "Türkçe — İstasyon, çalışıyor mu?",
        "Русский — Привет мир",
        "Ελληνικά — Καλημέρα κόσμε",
        "العربية — مرحبًا بالعالم",
        "বাংলা — লিনাক্সে বাংলা ফন্ট ঠিক",
        "हिन्दी — नमस्ते दुनिया",
        "ไทย — สวัสดีชาวโลก",
        "中文 — 你好, 世界",
        "日本語 — こんにちは世界",
        "한국어 — 안녕하세요 세계",
        "Deutsch (DE/AT) — Grüße aus Österreich, Straße",
        "Български (BG) — Здравей свят",
        "Čeština (CZ) — Dobrý den, žluťoučký kůň",
        "Ελληνικά (EL) — Καλημέρα κόσμε",
        "Español (ES) — Próximo, acción, niño",
        "Hrvatski (HR) — Dobar dan, čćžšđ",
        "Magyar (HU) — Jó napot kívánok, őű",
        "Italiano (IT) — Perché, città, caffè",
        "Lietuvių (LT) — Labas pasauli, ąčęėįšųūž",
        "Polski (PL) — Zażółć gęślą jaźń",
        "Português (PT) — Informação, São Paulo",
        "Română (RO) — Bună ziua, ăâșț",
        "Slovenčina (SK) — Dobrý deň, žĺčť š",
        "Slovenščina (SL) — Dober dan, čšž"
    ]
    
    # Create products from all languages
    products = []
    for i, lang_text in enumerate(test_languages):
        products.append({
            "name": f"Product {i+1:02d}: {lang_text}",
            "description": f"Description for {lang_text} - Testing worldwide language support",
            "sku": f"LANG-{i+1:03d}",
            "qty": 1,
            "unit_price": (i + 1) * 100.0,
            "currency": "USD",
            "total": (i + 1) * 100.0
        })
    
    # Calculate totals
    subtotal = sum(p["total"] for p in products)
    tax = subtotal * 0.1
    grand_total = subtotal + tax
    
    # Create comprehensive test request
    request = {
        "type": "invoice",
        "document_number": "WORLDWIDE-LANG-001",
        "date": "2024-01-15",
        "company": {
            "name": "Worldwide Languages Testing Company — বিশ্বব্যাপী ভাষা পরীক্ষা কোম্পানি",
            "address": "123 Global Street, International City — ১২ৃ গ্লোবাল স্ট্রিট, আন্তর্জাতিক শহর",
            "phone": "+1-800-WORLDWIDE",
            "email": "test@worldwide-languages.com"
        },
        "billing_address": {
            "name": "Global Customer — বিশ্বব্যাপী গ্রাহক",
            "address": "456 Customer Avenue — ৪৫৬ গ্রাহক এভিনিউ",
            "city": "Customer City — গ্রাহক শহর",
            "state": "Customer State — গ্রাহক রাজ্য",
            "postal_code": "12345",
            "country": "Global Country — বিশ্বব্যাপী দেশ"
        },
        "shipping_address": {
            "name": "Shipping Recipient — শিপিং প্রাপক",
            "address": "789 Shipping Street — ৭৮৯ শিপিং স্ট্রিট",
            "city": "Shipping City — শিপিং শহর",
            "state": "Shipping State — শিপিং রাজ্য",
            "postal_code": "54321",
            "country": "Shipping Country — শিপিং দেশ"
        },
        "products": products,
        "totals": {
            "subtotal": subtotal,
            "tax": tax,
            "grand_total": grand_total,
            "currency": "USD"
        },
        "notes": "Worldwide Language Test — বিশ্বব্যাপী ভাষা পরীক্ষা: This invoice tests rendering of 33 different languages and scripts including Latin, Cyrillic, Greek, Arabic, Bengali, Devanagari, Thai, Chinese, Japanese, Korean, and various European languages with diacritics. All text should render correctly with appropriate fonts.",
        "terms": "Language Support Terms — ভাষা সহায়তার শর্তাবলী: This system supports worldwide languages including RTL scripts (Arabic), complex scripts (Bengali, Hindi, Thai), CJK ideographs (Chinese, Japanese, Korean), and European languages with special characters. Font fallback ensures all characters display correctly.",
        "config": {
            "page_size": "A4",
            "watermark": "WORLDWIDE LANGUAGES TEST — বিশ্বব্যাপী ভাষা পরীক্ষা"
        }
    }
    
    # Save request for reference
    with open("examples/test_worldwide_languages_request.json", "w", encoding="utf-8") as f:
        json.dump(request, f, indent=2, ensure_ascii=False)
    
    print("Testing Worldwide Language Support...")
    print("=" * 80)
    print("🌍 LANGUAGES BEING TESTED:")
    print(f"   📊 Total Languages: {len(test_languages)}")
    print("   🔤 Scripts: Latin, Cyrillic, Greek, Arabic, Bengali, Devanagari, Thai, CJK")
    print("   📝 Special Features: RTL text, diacritics, complex scripts, ideographs")
    print()
    print("🎯 LANGUAGE SAMPLES:")
    for i, lang in enumerate(test_languages[:10]):  # Show first 10
        print(f"   {i+1:2d}. {lang}")
    print(f"   ... and {len(test_languages)-10} more languages")
    print()
    print("📋 DOCUMENT STRUCTURE:")
    print(f"   📦 Products: {len(products)} items (one per language)")
    print(f"   💰 Total Amount: ${grand_total:,.2f}")
    print(f"   📄 Expected Pages: {len(products)//20 + 1} (auto-pagination)")
    print("=" * 80)
    
    try:
        response = requests.post(
            "http://localhost:8000/api/pdf/generate",
            json=request,
            headers={"Content-Type": "application/json"},
            timeout=60  # Longer timeout for large document
        )
        
        if response.status_code == 200:
            with open("test_worldwide_languages.pdf", "wb") as f:
                f.write(response.content)
            
            print(f"✓ WORLDWIDE LANGUAGES PDF GENERATED SUCCESSFULLY!")
            print(f"  📄 File: test_worldwide_languages.pdf")
            print(f"  📊 Size: {len(response.content):,} bytes")
            print(f"  🌍 Languages: {len(test_languages)} different languages/scripts")
            print()
            print("🎯 VERIFICATION CHECKLIST:")
            print("   ✅ All 33 languages should render correctly")
            print("   ✅ Arabic text should be RTL and properly shaped")
            print("   ✅ Bengali text should use Bengali font")
            print("   ✅ Hindi text should use Devanagari font")
            print("   ✅ Chinese/Japanese text should render clearly")
            print("   ✅ European diacritics should display correctly")
            print("   ✅ Mixed script product names should work")
            print("   ✅ Company and address info should be multilingual")
            print("   ✅ Notes and terms should be multilingual")
            print("   ✅ Watermark should be multilingual")
            print()
            print("🔍 MANUAL VERIFICATION:")
            print("   1. Open test_worldwide_languages.pdf")
            print("   2. Check each product name renders correctly")
            print("   3. Verify no empty spaces or garbled characters")
            print("   4. Confirm Arabic text flows right-to-left")
            print("   5. Ensure all scripts are clearly readable")
            print("   6. Check auto-pagination works with large content")
            
        else:
            print(f"✗ PDF generation failed: {response.status_code}")
            print(f"  Error: {response.text}")
            
    except Exception as e:
        print(f"✗ Request failed: {e}")

if __name__ == "__main__":
    test_worldwide_languages()
