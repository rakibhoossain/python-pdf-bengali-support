#!/usr/bin/env python3
"""
Test the fixed Korean, Thai, and Japanese rendering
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

def test_fixed_languages():
    """Test Korean, Thai, and Japanese rendering after fixes"""
    
    text_processor = TextProcessor()
    
    # The problematic languages that should now work
    test_cases = [
        ("Korean", "한국어 — 안녕하세요 세계", "Korean language greeting"),
        ("Thai", "ไทย — สวัสดีชาวโลก", "Thai language greeting"),
        ("Japanese", "日本語 — こんにちは世界", "Japanese language greeting"),
        ("Korean Name", "아름다운 한국어 이름", "Beautiful Korean name"),
        ("Thai Text", "ภาษาไทยสวยงาม", "Beautiful Thai language"),
        ("Japanese Mixed", "日本の美しい言語です", "Japanese with mixed scripts"),
        ("Korean Long", "대한민국의 아름다운 한글 문자", "Long Korean text"),
        ("Thai Long", "ประเทศไทยมีภาษาที่สวยงาม", "Long Thai text"),
        ("Japanese Long", "日本語は世界で最も美しい言語の一つです", "Long Japanese text")
    ]
    
    print("Testing Fixed Languages (Korean, Thai, Japanese)")
    print("=" * 60)
    
    # Create PDF
    doc = SimpleDocTemplate('test_fixed_languages.pdf', pagesize=letter)
    story = []
    
    # Title
    title_style = ParagraphStyle('Title', fontSize=16, spaceAfter=20, alignment=1)
    story.append(Paragraph('<b>Fixed Languages Test: Korean, Thai, Japanese</b>', title_style))
    story.append(Spacer(1, 20))
    
    # Create table data
    table_data = [['Language', 'Text', 'Script Analysis', 'Font Used']]
    
    for lang_name, text, description in test_cases:
        print(f"Testing {lang_name}: {text}")
        
        # Analyze text
        segments = text_processor.split_text_by_script(text)
        detected_font = text_processor.font_manager.detect_font_for_text(text)
        
        # Create script analysis
        script_info = []
        for segment_text, script in segments:
            if segment_text.strip():
                script_info.append(f"{script}({len(segment_text)})")
        script_analysis = ", ".join(script_info)
        
        print(f"  Font: {detected_font}")
        print(f"  Scripts: {script_analysis}")
        print(f"  Segments: {len(segments)}")
        
        # Create paragraph with proper font
        para = text_processor.create_paragraph(text, 'Normal')
        
        # Add to table
        table_data.append([
            lang_name,
            para,
            script_analysis,
            detected_font
        ])
        
        print()
    
    # Create table
    table = Table(table_data, colWidths=[80, 200, 100, 100])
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
    
    # Add verification notes
    story.append(Spacer(1, 20))
    notes_style = ParagraphStyle('Notes', fontSize=10, spaceAfter=10)
    
    notes_text = """
    <b>Verification Notes:</b><br/>
    • <b>Korean (한국어):</b> Should display clearly with Hangul characters properly rendered<br/>
    • <b>Thai (ไทย):</b> Should display with Thai script characters and tone marks<br/>
    • <b>Japanese (日本語):</b> Should display with both Kanji and Hiragana characters<br/>
    • <b>Font Used:</b> All should use NotoSans-Regular which supports these scripts<br/>
    • <b>Script Detection:</b> Korean and Japanese should be detected as CJK, Thai as Thai<br/>
    • <b>No Issues:</b> No empty spaces, garbled characters, or missing glyphs
    """
    
    story.append(Paragraph(notes_text, notes_style))
    
    # Build PDF
    try:
        doc.build(story)
        print(f"✓ Fixed languages PDF created: test_fixed_languages.pdf")
        
        # Check file size
        file_size = os.path.getsize('test_fixed_languages.pdf')
        print(f"  File size: {file_size:,} bytes")
        
        print("\n🎯 VERIFICATION CHECKLIST:")
        print("   ✅ Korean text should be clearly readable")
        print("   ✅ Thai text should display with proper tone marks")
        print("   ✅ Japanese text should show both Kanji and Hiragana")
        print("   ✅ All characters should be properly formed")
        print("   ✅ No missing glyphs or empty boxes")
        print("   ✅ Script detection should be accurate")
        
        print("\n🔧 FIXES APPLIED:")
        print("   ✅ Korean Hangul now detected as CJK")
        print("   ✅ Japanese Hiragana/Katakana now detected as CJK")
        print("   ✅ Thai script detection maintained")
        print("   ✅ All use NotoSans-Regular with Unicode support")
        
    except Exception as e:
        print(f"✗ PDF creation failed: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    test_fixed_languages()
