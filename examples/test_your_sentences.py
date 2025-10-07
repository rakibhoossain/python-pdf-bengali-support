#!/usr/bin/env python3
"""
Direct test with the exact sentences provided by the user
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.pagesizes import letter
from reportlab.lib import colors
from reportlab.lib.enums import TA_LEFT

def test_user_sentences():
    """Test the exact sentences provided by the user"""
    
    # Initialize font manager first
    from src.utils.font_manager import font_manager
    from src.utils.text_utils import TextProcessor
    
    text_processor = TextProcessor()
    
    print("Testing User-Provided Sentences")
    print("=" * 50)
    
    # The exact sentences from the user
    sentences = [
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
    
    # Create PDF
    doc = SimpleDocTemplate('test_user_sentences.pdf', pagesize=letter)
    story = []
    
    # Title
    title_style = ParagraphStyle('Title', fontSize=18, spaceAfter=20, alignment=1)
    story.append(Paragraph('<b>User Sentences Test</b>', title_style))
    story.append(Spacer(1, 20))
    
    # Test each sentence
    for i, sentence in enumerate(sentences, 1):
        print(f"Testing sentence {i:2d}: {sentence}")
        
        # Analyze the sentence
        detected_font = font_manager.detect_font_for_text(sentence)
        print(f"  Detected font: {detected_font}")
        
        # Create paragraph using text processor
        try:
            para = text_processor.create_paragraph(sentence, 'Normal')
            story.append(para)
            story.append(Spacer(1, 8))
            print(f"  ✓ Paragraph created successfully")
        except Exception as e:
            print(f"  ✗ Paragraph creation failed: {e}")
            # Fallback to basic paragraph
            styles = getSampleStyleSheet()
            fallback_para = Paragraph(f"FAILED: {sentence}", styles['Normal'])
            story.append(fallback_para)
            story.append(Spacer(1, 8))
        
        print()
    
    # Build PDF
    try:
        doc.build(story)
        print("✓ PDF created successfully: test_user_sentences.pdf")
        
        # Check file size
        file_size = os.path.getsize('test_user_sentences.pdf')
        print(f"  File size: {file_size:,} bytes")
        
        print("\n🔍 MANUAL VERIFICATION NEEDED:")
        print("   1. Open test_user_sentences.pdf")
        print("   2. Check each sentence line by line")
        print("   3. Look for:")
        print("      - Empty spaces where text should be")
        print("      - Garbled or incorrect characters")
        print("      - Missing diacritics or special characters")
        print("      - Proper rendering of non-Latin scripts")
        print("   4. Report which specific sentences are not working")
        
    except Exception as e:
        print(f"✗ PDF creation failed: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    test_user_sentences()
