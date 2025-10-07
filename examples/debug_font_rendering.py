#!/usr/bin/env python3
"""
Debug font rendering issues - comprehensive test
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.pagesizes import letter
from reportlab.pdfbase import pdfmetrics
from src.utils.font_manager import font_manager
from src.utils.text_utils import TextProcessor
import unicodedata

def debug_font_rendering():
    """Debug font rendering with various approaches"""
    
    # Initialize
    text_processor = TextProcessor()
    
    # Test texts in different scripts
    test_texts = {
        'English': 'Hello World - English Text',
        'Bengali': 'বাংলা টেক্সট - হ্যালো ওয়ার্ল্ড',
        'Arabic': 'النص العربي - مرحبا بالعالم',
        'Hindi': 'हिंदी पाठ - नमस्ते दुनिया',
        'Chinese': '中文文本 - 你好世界',
        'Mixed': 'English + বাংলা + العربية + 中文'
    }
    
    print("=" * 60)
    print("FONT RENDERING DEBUG TEST")
    print("=" * 60)
    
    # Check registered fonts
    registered_fonts = pdfmetrics.getRegisteredFontNames()
    print(f"Registered fonts: {registered_fonts}")
    print()
    
    # Create PDF document
    doc = SimpleDocTemplate('debug_font_rendering.pdf', pagesize=letter)
    story = []
    
    # Add title
    title_style = ParagraphStyle('Title', fontSize=16, spaceAfter=20)
    story.append(Paragraph('<b>Font Rendering Debug Test</b>', title_style))
    story.append(Spacer(1, 20))
    
    for script_name, text in test_texts.items():
        print(f"Testing {script_name}: {text}")
        
        # Character analysis
        print(f"  Characters: {[c for c in text]}")
        print(f"  Unicode names: {[unicodedata.name(c, 'UNKNOWN') for c in text if c.strip()]}")
        
        # Script detection
        segments = text_processor.split_text_by_script(text)
        print(f"  Script segments: {segments}")
        
        # Font detection
        font_name = text_processor.font_manager.detect_font_for_text(text)
        print(f"  Detected font: {font_name}")
        
        # Test 1: Direct font assignment
        try:
            direct_style = ParagraphStyle(f'Direct_{script_name}', fontName=font_name, fontSize=12)
            para1 = Paragraph(f'<b>Direct {script_name}:</b> {text}', direct_style)
            story.append(para1)
            print(f"  ✓ Direct font assignment works")
        except Exception as e:
            print(f"  ✗ Direct font assignment failed: {e}")
            # Fallback to default
            para1 = Paragraph(f'<b>Direct {script_name} (FAILED):</b> {text}', getSampleStyleSheet()['Normal'])
            story.append(para1)
        
        # Test 2: Using text processor
        try:
            para2 = text_processor.create_paragraph(f'TextProcessor {script_name}: {text}', 'Normal')
            story.append(para2)
            print(f"  ✓ TextProcessor works")
        except Exception as e:
            print(f"  ✗ TextProcessor failed: {e}")
            para2 = Paragraph(f'TextProcessor {script_name} (FAILED): {text}', getSampleStyleSheet()['Normal'])
            story.append(para2)
        
        # Test 3: Manual font tags
        try:
            formatted_text = text_processor._create_mixed_script_text(text)
            manual_style = ParagraphStyle(f'Manual_{script_name}', fontSize=12)
            para3 = Paragraph(f'Manual Tags {script_name}: {formatted_text}', manual_style)
            story.append(para3)
            print(f"  ✓ Manual font tags work")
            print(f"  Formatted: {formatted_text}")
        except Exception as e:
            print(f"  ✗ Manual font tags failed: {e}")
            para3 = Paragraph(f'Manual Tags {script_name} (FAILED): {text}', getSampleStyleSheet()['Normal'])
            story.append(para3)
        
        story.append(Spacer(1, 15))
        print()
    
    # Test 4: Character-by-character analysis for problematic text
    problematic_text = 'বহুভাষিক প্রযুক্তি কোম্পানি লিমিটেড'
    print(f"DETAILED ANALYSIS: {problematic_text}")
    print("Character-by-character breakdown:")
    
    for i, char in enumerate(problematic_text):
        if char.strip():  # Skip whitespace
            try:
                unicode_name = unicodedata.name(char)
                script = text_processor._get_character_script(char)
                font = text_processor.font_manager.detect_font_for_text(char)
                print(f"  [{i:2d}] '{char}' -> {unicode_name} -> {script} -> {font}")
            except Exception as e:
                print(f"  [{i:2d}] '{char}' -> ERROR: {e}")
    
    # Build PDF
    try:
        doc.build(story)
        print("\n✓ Debug PDF created successfully: debug_font_rendering.pdf")
    except Exception as e:
        print(f"\n✗ PDF creation failed: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    debug_font_rendering()
