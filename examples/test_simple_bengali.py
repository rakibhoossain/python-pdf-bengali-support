#!/usr/bin/env python3
"""
Simple Bengali text test to isolate the issue
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.pagesizes import letter
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont

def test_simple_bengali():
    """Test simple Bengali text rendering"""
    
    print("Testing simple Bengali text rendering...")
    
    # Manual font registration (to ensure it's working)
    font_path = "/Users/rakib/Projects/pdf/fonts/NotoSansBengali-Regular.ttf"
    if os.path.exists(font_path):
        font = TTFont('NotoSansBengali-Regular', font_path)
        pdfmetrics.registerFont(font)
        print(f"✓ Font registered: {font_path}")
    else:
        print(f"✗ Font not found: {font_path}")
        return
    
    # Test texts
    test_texts = [
        "Simple English text",
        "বাংলা",  # Simple Bengali word
        "বাংলা টেক্সট",  # Bengali with space
        "বহুভাষিক প্রযুক্তি কোম্পানি লিমিটেড",  # Complex Bengali text from your example
        "English + বাংলা mixed text"  # Mixed text
    ]
    
    # Create PDF
    doc = SimpleDocTemplate('test_simple_bengali.pdf', pagesize=letter)
    story = []
    
    # Title
    title_style = ParagraphStyle('Title', fontSize=16, fontName='Helvetica-Bold', spaceAfter=20)
    story.append(Paragraph('<b>Simple Bengali Text Test</b>', title_style))
    story.append(Spacer(1, 20))
    
    for i, text in enumerate(test_texts):
        print(f"Testing: {text}")
        
        # Method 1: Direct Bengali font
        try:
            bengali_style = ParagraphStyle(f'Bengali{i}', fontSize=14, fontName='NotoSansBengali-Regular', spaceAfter=10)
            para = Paragraph(f'Direct Bengali Font: {text}', bengali_style)
            story.append(para)
            print(f"  ✓ Direct Bengali font works")
        except Exception as e:
            print(f"  ✗ Direct Bengali font failed: {e}")
        
        # Method 2: Font tags
        try:
            default_style = ParagraphStyle(f'Default{i}', fontSize=14, spaceAfter=10)
            tagged_text = f'Font Tags: <font name="NotoSansBengali-Regular">{text}</font>'
            para = Paragraph(tagged_text, default_style)
            story.append(para)
            print(f"  ✓ Font tags work")
        except Exception as e:
            print(f"  ✗ Font tags failed: {e}")
        
        story.append(Spacer(1, 10))
    
    # Build PDF
    try:
        doc.build(story)
        print("\n✓ Simple Bengali PDF created: test_simple_bengali.pdf")
        
        # Check file size
        file_size = os.path.getsize('test_simple_bengali.pdf')
        print(f"  File size: {file_size} bytes")
        
    except Exception as e:
        print(f"\n✗ PDF creation failed: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    test_simple_bengali()
