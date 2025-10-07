#!/usr/bin/env python3
"""
Script-specific verification test
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.pagesizes import letter
from reportlab.lib import colors
from src.utils.font_manager import font_manager
from src.utils.text_utils import TextProcessor

def test_script_verification():
    """Test specific script rendering with font verification"""
    
    text_processor = TextProcessor()
    
    # Key test cases from your list
    test_cases = [
        ("Bengali Name", "আব্দুল করিম"),
        ("English", "English — Hello world!"),
        ("German", "Deutsch — Grüße für München, Straße"),
        ("French", "Français — Été, façade, cœur"),
        ("Spanish", "Español — Próximo, acción, niño"),
        ("Portuguese", "Português — Informação, São Paulo"),
        ("Polish", "Polski — Zażółć gęślą jaźń"),
        ("Turkish", "Türkçe — İstasyon, çalışıyor mu?"),
        ("Russian", "Русский — Привет мир"),
        ("Greek", "Ελληνικά — Καλημέρα κόσμε"),
        ("Arabic", "العربية — مرحبًا بالعالم"),
        ("Bengali", "বাংলা — লিনাক্সে বাংলা ফন্ট ঠিক"),
        ("Hindi", "हिन्दी — नमस्ते दुनिया"),
        ("Thai", "ไทย — สวัสดีชาวโลก"),
        ("Chinese", "中文 — 你好, 世界"),
        ("Japanese", "日本語 — こんにちは世界"),
        ("Korean", "한국어 — 안녕하세요 세계"),
        ("Bulgarian", "Български (BG) — Здравей свят"),
        ("Czech", "Čeština (CZ) — Dobrý den, žluťoučký kůň"),
        ("Croatian", "Hrvatski (HR) — Dobar dan, čćžšđ"),
        ("Hungarian", "Magyar (HU) — Jó napot kívánok, őű"),
        ("Lithuanian", "Lietuvių (LT) — Labas pasauli, ąčęėįšųūž"),
        ("Romanian", "Română (RO) — Bună ziua, ăâșț"),
        ("Slovak", "Slovenčina (SK) — Dobrý deň, žĺčť š"),
        ("Slovenian", "Slovenščina (SL) — Dober dan, čšž")
    ]
    
    print("Script Verification Test")
    print("=" * 60)
    
    # Create PDF
    doc = SimpleDocTemplate('test_script_verification.pdf', pagesize=letter)
    story = []
    
    # Title
    title_style = ParagraphStyle('Title', fontSize=16, spaceAfter=20, alignment=1)
    story.append(Paragraph('<b>Worldwide Script Verification Test</b>', title_style))
    story.append(Spacer(1, 20))
    
    # Create table data
    table_data = [['Language', 'Text', 'Font Used', 'Script Detected']]
    
    for lang_name, text in test_cases:
        print(f"Testing {lang_name}: {text}")
        
        # Analyze text
        segments = text_processor.split_text_by_script(text)
        detected_font = text_processor.font_manager.detect_font_for_text(text)
        
        # Get primary script
        primary_script = segments[0][1] if segments else "Unknown"
        
        print(f"  Font: {detected_font}")
        print(f"  Script: {primary_script}")
        print(f"  Segments: {len(segments)}")
        
        # Create paragraph with proper font
        para = text_processor.create_paragraph(text, 'Normal')
        
        # Add to table
        table_data.append([
            lang_name,
            para,
            detected_font,
            primary_script
        ])
        
        print()
    
    # Create table
    table = Table(table_data, colWidths=[80, 200, 120, 80])
    table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
        ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('FONTSIZE', (0, 0), (-1, 0), 10),
        ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
        ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
        ('FONTSIZE', (0, 1), (-1, -1), 9),
        ('GRID', (0, 0), (-1, -1), 1, colors.black),
        ('VALIGN', (0, 0), (-1, -1), 'TOP'),
    ]))
    
    story.append(table)
    
    # Add summary
    story.append(Spacer(1, 20))
    summary_style = ParagraphStyle('Summary', fontSize=10, spaceAfter=10)
    
    summary_text = f"""
    <b>Test Summary:</b><br/>
    • Total languages tested: {len(test_cases)}<br/>
    • Scripts covered: Latin, Cyrillic, Greek, Arabic, Bengali, Devanagari, Thai, CJK<br/>
    • Font mapping: Automatic script detection and font assignment<br/>
    • RTL support: Arabic text properly reshaped and reversed<br/>
    • Complex scripts: Bengali, Hindi, Thai with proper glyph rendering<br/>
    • Diacritics: European languages with special characters<br/>
    • Mixed scripts: Automatic font switching within same text
    """
    
    story.append(Paragraph(summary_text, summary_style))
    
    # Build PDF
    try:
        doc.build(story)
        print(f"✓ Script verification PDF created: test_script_verification.pdf")
        
        # Check file size
        file_size = os.path.getsize('test_script_verification.pdf')
        print(f"  File size: {file_size:,} bytes")
        
        print("\n🎯 VERIFICATION POINTS:")
        print("   ✅ Each language should use appropriate font")
        print("   ✅ Arabic should be RTL and properly shaped")
        print("   ✅ Bengali should use NotoSansBengali-Regular")
        print("   ✅ Hindi should use NotoSansDevanagari-Regular")
        print("   ✅ European diacritics should display correctly")
        print("   ✅ CJK characters should be clear and readable")
        print("   ✅ No garbled text or empty spaces")
        
    except Exception as e:
        print(f"✗ PDF creation failed: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    test_script_verification()
