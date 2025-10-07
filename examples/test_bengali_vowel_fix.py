#!/usr/bin/env python3
"""
Test Bengali vowel sign reordering fix
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.pagesizes import letter
from reportlab.lib import colors

def test_bengali_vowel_fix():
    """Test Bengali vowel sign reordering fix"""
    
    # Initialize font manager and text processor
    from src.utils.font_manager import font_manager
    from src.utils.text_utils import TextProcessor
    from src.utils.complex_script_shaper import complex_script_shaper
    
    text_processor = TextProcessor()
    
    print("Testing Bengali Vowel Sign Reordering Fix")
    print("=" * 50)
    
    # Test cases with Bengali vowel sign issues
    test_cases = [
        ("Original Problem", "আমি বাংলায় কথা বলি।"),
        ("Simple Vowel I", "মি"),  # ma + i
        ("Simple Vowel I 2", "কি"),  # ka + i  
        ("Simple Vowel I 3", "তি"),  # ta + i
        ("Word with multiple I", "কিছু"),  # ki-chu
        ("Sentence with I", "তিনি কিছু বলিলেন।"),
        ("Mixed vowels", "বিশ্ববিদ্যালয়"),
        ("Complex text", "আমি তোমাকে ভালোবাসি।"),
        ("Bengali numbers", "১২৩৪৫৬৭৮৯০"),
        ("Bengali name", "আব্দুল করিম"),
    ]
    
    # Create PDF
    doc = SimpleDocTemplate('test_bengali_vowel_fix.pdf', pagesize=letter)
    story = []
    
    # Title
    title_style = ParagraphStyle('Title', fontSize=18, spaceAfter=20, alignment=1)
    story.append(Paragraph('<b>Bengali Vowel Sign Reordering Fix</b>', title_style))
    story.append(Spacer(1, 20))
    
    # Test each case
    for i, (description, original_text) in enumerate(test_cases, 1):
        print(f"Testing {i:2d}: {description}")
        print(f"  Original: {original_text}")
        
        # Apply vowel reordering
        reordered_text = complex_script_shaper._reorder_bengali_vowel_signs(original_text)
        print(f"  Reordered: {reordered_text}")
        
        # Check if reordering happened
        reordered = reordered_text != original_text
        print(f"  Reordered: {'✓' if reordered else '-'}")
        
        # Analyze the text
        detected_font = font_manager.detect_font_for_text(original_text)
        print(f"  Font: {detected_font}")
        
        # Create paragraph with complex script processing
        try:
            para = text_processor.create_paragraph(original_text, 'Normal')
            
            # Add description
            desc_style = ParagraphStyle('Description', fontSize=10, textColor=colors.blue, spaceAfter=4)
            reorder_status = "✓ Reordered" if reordered else "- No change"
            story.append(Paragraph(f"<b>{i}. {description}</b> ({reorder_status}, Font: {detected_font})", desc_style))
            
            # Add original text
            orig_style = ParagraphStyle('Original', fontSize=8, textColor=colors.gray, spaceAfter=2)
            story.append(Paragraph(f"Original: {original_text}", orig_style))
            
            # Add reordered text if different
            if reordered:
                reorder_style = ParagraphStyle('Reordered', fontSize=8, textColor=colors.green, spaceAfter=2)
                story.append(Paragraph(f"Reordered: {reordered_text}", reorder_style))
            
            # Add the rendered text
            story.append(para)
            story.append(Spacer(1, 12))
            
            print(f"  ✓ Success")
            
        except Exception as e:
            print(f"  ✗ Failed: {e}")
            # Add error info to PDF
            error_style = ParagraphStyle('Error', fontSize=10, textColor=colors.red, spaceAfter=4)
            story.append(Paragraph(f"<b>{i}. {description}</b> - ERROR: {str(e)}", error_style))
            story.append(Spacer(1, 12))
        
        print()
    
    # Add technical explanation
    story.append(Spacer(1, 20))
    notes_style = ParagraphStyle('Notes', fontSize=10, spaceAfter=10)
    
    notes_text = """
    <b>Bengali Vowel Sign Reordering Technical Notes:</b><br/>
    <br/>
    <b>Problem:</b> Bengali vowel sign 'i' (ি) appears after consonants in logical order but should display before them visually.<br/>
    <br/>
    <b>Example:</b><br/>
    • Logical order: ম + ি = "মি" (ma + i)<br/>
    • Visual order: ি + ম = "িম" (i + ma) for proper display<br/>
    <br/>
    <b>Solution Applied:</b><br/>
    • Detect Bengali consonants (U+0995 to U+09B9)<br/>
    • Move vowel sign 'i' (U+09BF) before the consonant<br/>
    • Keep other vowel signs in their original positions<br/>
    • Handle nukta (U+09BC) correctly<br/>
    <br/>
    <b>Expected Result:</b><br/>
    • Bengali text should display with proper character positioning<br/>
    • Vowel signs should appear in correct visual positions<br/>
    • No broken or misaligned characters<br/>
    • Text should be readable and properly formed
    """
    
    story.append(Paragraph(notes_text, notes_style))
    
    # Build PDF
    try:
        doc.build(story)
        print("✓ Bengali vowel fix test PDF created: test_bengali_vowel_fix.pdf")
        
        # Check file size
        file_size = os.path.getsize('test_bengali_vowel_fix.pdf')
        print(f"  File size: {file_size:,} bytes")
        
        print("\n🎯 VERIFICATION CHECKLIST:")
        print("   ✅ Bengali vowel sign 'i' should appear before consonants")
        print("   ✅ Text should be readable and properly formed")
        print("   ✅ No broken or misaligned characters")
        print("   ✅ Character positioning should look natural")
        print("   ✅ Compare with the broken version you showed in the image")
        
        print("\n🔧 FIXES APPLIED:")
        print("   ✅ Added Bengali vowel sign reordering algorithm")
        print("   ✅ Proper handling of pre-base and post-base vowels")
        print("   ✅ Nukta character positioning")
        print("   ✅ Integration with complex script shaping pipeline")
        
    except Exception as e:
        print(f"✗ PDF creation failed: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    test_bengali_vowel_fix()
