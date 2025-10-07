#!/usr/bin/env python3
"""
Test script to generate PDF with 150 products for auto page break testing
Tests multi-language product names and long descriptions
"""

import json
import requests
import random
from decimal import Decimal

# Multi-language product names for testing
PRODUCT_NAMES = [
    # English
    "Premium Wireless Headphones", "Smart Home Security Camera", "Bluetooth Speaker",
    "Laptop Computer", "Gaming Mouse", "Mechanical Keyboard", "USB-C Hub",
    "Portable Charger", "Smartphone Case", "Tablet Stand",
    
    # Bengali (বাংলা)
    "প্রিমিয়াম ওয়্যারলেস হেডফোন", "স্মার্ট হোম সিকিউরিটি ক্যামেরা", "ব্লুটুথ স্পিকার",
    "ল্যাপটপ কম্পিউটার", "গেমিং মাউস", "মেকানিক্যাল কীবোর্ড", "ইউএসবি-সি হাব",
    "পোর্টেবল চার্জার", "স্মার্টফোন কেস", "ট্যাবলেট স্ট্যান্ড",
    
    # Hindi (हिन्दी)
    "प्रीमियम वायरलेस हेडफोन", "स्मार्ट होम सिक्योरिटी कैमरा", "ब्लूटूथ स्पीकर",
    "लैपटॉप कंप्यूटर", "गेमिंग माउस", "मैकेनिकल कीबोर्ड", "यूएसबी-सी हब",
    "पोर्टेबल चार्जर", "स्मार्टफोन केस", "टैबलेट स्टैंड",
    
    # Arabic (العربية)
    "سماعات رأس لاسلكية متميزة", "كاميرا أمان منزلية ذكية", "مكبر صوت بلوتوث",
    "جهاز كمبيوتر محمول", "فأرة ألعاب", "لوحة مفاتيح ميكانيكية", "محور يو إس بي سي",
    "شاحن محمول", "حافظة هاتف ذكي", "حامل جهاز لوحي",
    
    # Chinese (中文)
    "高级无线耳机", "智能家居安全摄像头", "蓝牙扬声器",
    "笔记本电脑", "游戏鼠标", "机械键盘", "USB-C集线器",
    "便携式充电器", "智能手机保护套", "平板电脑支架",
    
    # Japanese (日本語)
    "プレミアムワイヤレスヘッドフォン", "スマートホームセキュリティカメラ", "Bluetoothスピーカー",
    "ノートパソコン", "ゲーミングマウス", "メカニカルキーボード", "USB-Cハブ",
    "ポータブル充電器", "スマートフォンケース", "タブレットスタンド",
]

DESCRIPTIONS = [
    "High-quality product with excellent features",
    "Professional grade equipment for demanding users",
    "Compact and portable design for everyday use",
    "Advanced technology with user-friendly interface",
    "Durable construction with premium materials",
    "Energy-efficient design with long battery life",
    "Ergonomic design for comfortable extended use",
    "Multi-functional device with versatile applications",
    "State-of-the-art technology with cutting-edge features",
    "Reliable performance with consistent quality",
    "Innovative design with modern aesthetics",
    "Cost-effective solution for budget-conscious users",
    "Heavy-duty construction for industrial applications",
    "Lightweight and portable for travel convenience",
    "User-friendly interface with intuitive controls",
]

def generate_150_products():
    """Generate 150 products with varying names and descriptions"""
    products = []
    
    for i in range(150):
        # Select random product name and description
        name = random.choice(PRODUCT_NAMES)
        description = random.choice(DESCRIPTIONS)
        
        # Add product number to make each unique
        name_with_number = f"{name} - Model {i+1:03d}"
        
        # Random price between $10 and $500
        unit_price = round(random.uniform(10.0, 500.0), 2)
        qty = random.randint(1, 10)
        total = round(unit_price * qty, 2)
        
        product = {
            "name": name_with_number,
            "description": description,
            "sku": f"SKU-{i+1:03d}",
            "qty": qty,
            "unit_price": unit_price,
            "currency": "USD",
            "total": total
        }
        products.append(product)
    
    return products

def create_test_request():
    """Create test request with 150 products"""
    products = generate_150_products()
    
    # Calculate totals
    subtotal = sum(Decimal(str(p["total"])) for p in products)
    tax = subtotal * Decimal("0.10")  # 10% tax
    grand_total = subtotal + tax
    
    request = {
        "type": "invoice",
        "document_number": "INV-150-PRODUCTS-001",
        "date": "2024-01-15",
        "company": {
            "name": "Multi-Language Test Company Ltd.",
            "address": "123 Unicode Street, Global City, International District",
            "phone": "+1 234 567 8900",
            "email": "test@multilang.com"
        },
        "billing_address": {
            "name": "John Doe (জন ডো / जॉन डो / جون دو / 约翰·多伊)",
            "address": "456 Customer Avenue, Customer City, Customer State",
            "country": "USA"
        },
        "products": products,
        "totals": {
            "subtotal": float(subtotal),
            "tax": float(tax),
            "grand_total": float(grand_total),
            "currency": "USD"
        },
        "config": {
            "page_size": "A4",
            "watermark": "150 PRODUCTS TEST"
        }
    }
    
    return request

def test_150_products_pdf():
    """Test PDF generation with 150 products"""
    print("Generating test request with 150 products...")
    request = create_test_request()
    
    # Save request to file for inspection
    with open("examples/test_150_products_request.json", "w", encoding="utf-8") as f:
        json.dump(request, f, indent=2, ensure_ascii=False)
    
    print(f"Generated {len(request['products'])} products")
    print(f"Total amount: ${request['totals']['grand_total']:,.2f}")
    
    # Test API call
    try:
        print("Sending request to PDF API...")
        response = requests.post(
            "http://localhost:8000/api/pdf/generate",
            json=request,
            headers={"Content-Type": "application/json"},
            timeout=60
        )
        
        if response.status_code == 200:
            # Save PDF
            with open("examples/test_150_products.pdf", "wb") as f:
                f.write(response.content)
            
            print(f"✓ PDF generated successfully!")
            print(f"  File size: {len(response.content):,} bytes")
            print(f"  Saved to: examples/test_150_products.pdf")
            
            # Check if it's a multi-page document
            if len(response.content) > 100000:  # Rough estimate for multi-page
                print("  ✓ Appears to be multi-page document (auto page break working)")
            
        else:
            print(f"✗ PDF generation failed: {response.status_code}")
            print(f"  Error: {response.text}")
            
    except Exception as e:
        print(f"✗ Request failed: {e}")

if __name__ == "__main__":
    test_150_products_pdf()
