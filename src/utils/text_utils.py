"""
Text processing utilities for multi-language PDF generation
"""

import unicodedata
import logging
from typing import List, Tuple, Optional
from bidi.algorithm import get_display
from arabic_reshaper import reshape

from src.utils.arabic_reshaper import reshape_text, is_rtl_text
from src.utils.font_manager import font_manager
from src.utils.complex_script_shaper import shape_complex_text

logger = logging.getLogger(__name__)


class TextProcessor:
    """Handles text processing for multi-language support"""
    
    def __init__(self):
        self.font_manager = font_manager
    
    def process_text(self, text: str, font_name: Optional[str] = None) -> Tuple[str, str, bool]:
        """
        Process text for proper display in PDF

        Returns:
            Tuple of (processed_text, font_name, is_rtl)
        """
        if not text:
            return "", self.font_manager.get_default_font(), False

        # Detect if text is RTL
        is_rtl = self.is_rtl_text(text)

        # Process RTL text
        if is_rtl:
            processed_text = self.process_rtl_text(text)
        else:
            processed_text = text

        # Detect appropriate font if not specified
        if not font_name:
            font_name = self.font_manager.detect_font_for_text(text)

        return processed_text, font_name, is_rtl

    def create_paragraph(self, text: str, style_name: str = 'Normal', font_name: Optional[str] = None):
        """
        Create a ReportLab Paragraph with proper font and text processing for mixed scripts

        Args:
            text: Text content
            style_name: ReportLab style name
            font_name: Optional specific font name

        Returns:
            ReportLab Paragraph object
        """
        from reportlab.platypus import Paragraph
        from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
        from reportlab.lib.enums import TA_LEFT, TA_RIGHT

        if not text:
            return Paragraph("", getSampleStyleSheet()[style_name])

        # Handle mixed-script text by creating font-tagged segments
        formatted_text = self._create_mixed_script_text(text)

        # Detect overall text direction (RTL if majority is RTL)
        is_rtl = self.is_rtl_text(text)

        # Get base style
        styles = getSampleStyleSheet()
        base_style = styles[style_name]

        # Create custom style with default font
        default_font = font_name or self.font_manager.get_default_font()
        custom_style = ParagraphStyle(
            name=f'{style_name}_mixed_script',
            parent=base_style,
            fontName=default_font,
            alignment=TA_RIGHT if is_rtl else TA_LEFT
        )

        # Create paragraph with formatted text
        return Paragraph(formatted_text, custom_style)

    def _create_mixed_script_text(self, text: str) -> str:
        """
        Create ReportLab-formatted text with font tags for different scripts

        Args:
            text: Input text with mixed scripts

        Returns:
            ReportLab-formatted text with font tags
        """
        if not text:
            return ""

        # Split text by script and create font-tagged segments
        segments = self.split_text_by_script(text)
        formatted_segments = []

        for segment_text, script in segments:
            if not segment_text.strip():
                formatted_segments.append(segment_text)
                continue

            # Get appropriate font for this script
            font_name = self.font_manager.detect_font_for_text(segment_text)

            # Process complex scripts (Bengali, Devanagari, etc.)
            if script in ['Bengali', 'Devanagari', 'Thai']:
                try:
                    # Get font path for complex script shaping
                    font_path = self._get_font_path(font_name)
                    if font_path:
                        segment_text = shape_complex_text(segment_text, script, font_path)
                except Exception as e:
                    logger.warning(f"Failed to shape {script} text: {e}")

            # Process RTL text if needed
            if self.is_rtl_text(segment_text):
                segment_text = self.process_rtl_text(segment_text)

            # Create font tag for this segment
            if font_name != self.font_manager.get_default_font():
                formatted_segments.append(f'<font name="{font_name}">{segment_text}</font>')
            else:
                formatted_segments.append(segment_text)

        return ''.join(formatted_segments)

    def _get_font_path(self, font_name: str) -> Optional[str]:
        """Get the file path for a font name"""
        try:
            # Check if font is in our font cache
            if hasattr(self.font_manager, 'font_cache') and font_name in self.font_manager.font_cache:
                font_obj = self.font_manager.font_cache[font_name]
                if hasattr(font_obj, 'face') and hasattr(font_obj.face, 'filename'):
                    return font_obj.face.filename

            # Fallback: construct path based on font name
            import os
            fonts_dir = "/Users/rakib/Projects/pdf/fonts"
            font_file = f"{font_name}.ttf"
            font_path = os.path.join(fonts_dir, font_file)

            if os.path.exists(font_path):
                return font_path

            return None
        except Exception as e:
            logger.warning(f"Failed to get font path for {font_name}: {e}")
            return None

    def is_rtl_text(self, text: str) -> bool:
        """Check if text should be displayed right-to-left"""
        return is_rtl_text(text)
    
    def process_rtl_text(self, text: str) -> str:
        """Process RTL text for proper display"""
        try:
            # Use our simplified Arabic reshaper first
            reshaped = reshape_text(text)
            
            # For more complex bidirectional text, use python-bidi
            if self._has_mixed_direction(text):
                try:
                    # Use python-bidi for complex bidirectional text
                    display_text = get_display(reshaped)
                    return display_text
                except Exception as e:
                    logger.warning(f"Failed to process bidirectional text with python-bidi: {e}")
                    return reshaped
            
            return reshaped
            
        except Exception as e:
            logger.error(f"Failed to process RTL text: {e}")
            return text
    
    def _has_mixed_direction(self, text: str) -> bool:
        """Check if text has mixed LTR and RTL characters"""
        has_ltr = False
        has_rtl = False
        
        for char in text:
            direction = unicodedata.bidirectional(char)
            if direction in ('L', 'LRE', 'LRO'):
                has_ltr = True
            elif direction in ('R', 'AL', 'RLE', 'RLO'):
                has_rtl = True
            
            if has_ltr and has_rtl:
                return True
        
        return False
    
    def split_text_by_script(self, text: str) -> List[Tuple[str, str]]:
        """
        Split text into segments by script/language
        
        Returns:
            List of (text_segment, script_name) tuples
        """
        if not text:
            return []
        
        segments = []
        current_segment = ""
        current_script = None
        
        for char in text:
            char_script = self._get_character_script(char)
            
            if char_script != current_script:
                if current_segment:
                    segments.append((current_segment, current_script or "Latin"))
                current_segment = char
                current_script = char_script
            else:
                current_segment += char
        
        if current_segment:
            segments.append((current_segment, current_script or "Latin"))
        
        return segments
    
    def _get_character_script(self, char: str) -> Optional[str]:
        """Get the Unicode script for a character"""
        try:
            # Use unicodedata to get script information
            name = unicodedata.name(char, "")
            if name:
                # Extract script from character name
                if "ARABIC" in name:
                    return "Arabic"
                elif "CJK" in name or "IDEOGRAPH" in name:
                    return "CJK"
                elif "HANGUL" in name:  # Korean Hangul characters
                    return "CJK"  # Treat Hangul as CJK for font purposes
                elif "HIRAGANA" in name or "KATAKANA" in name:  # Japanese syllabaries
                    return "CJK"  # Treat Japanese syllabaries as CJK for font purposes
                elif "DEVANAGARI" in name:
                    return "Devanagari"
                elif "BENGALI" in name:
                    return "Bengali"
                elif "THAI" in name:
                    return "Thai"
                elif "HEBREW" in name:
                    return "Hebrew"
                elif "CYRILLIC" in name:
                    return "Cyrillic"
                elif "GREEK" in name:
                    return "Greek"
            
            # Fallback to code point ranges
            code_point = ord(char)
            
            if 0x0600 <= code_point <= 0x06FF or 0x0750 <= code_point <= 0x077F:
                return "Arabic"
            elif 0x4E00 <= code_point <= 0x9FFF or 0x3400 <= code_point <= 0x4DBF:
                return "CJK"
            elif 0xAC00 <= code_point <= 0xD7AF:  # Korean Hangul Syllables
                return "CJK"  # Treat Hangul as CJK for font purposes
            elif 0x1100 <= code_point <= 0x11FF:  # Korean Hangul Jamo
                return "CJK"  # Treat Hangul as CJK for font purposes
            elif 0x3040 <= code_point <= 0x309F:  # Japanese Hiragana
                return "CJK"  # Treat Hiragana as CJK for font purposes
            elif 0x30A0 <= code_point <= 0x30FF:  # Japanese Katakana
                return "CJK"  # Treat Katakana as CJK for font purposes
            elif 0x0900 <= code_point <= 0x097F:
                return "Devanagari"
            elif 0x0980 <= code_point <= 0x09FF:
                return "Bengali"
            elif 0x0E00 <= code_point <= 0x0E7F:
                return "Thai"
            elif 0x0590 <= code_point <= 0x05FF:
                return "Hebrew"
            elif 0x0400 <= code_point <= 0x04FF:
                return "Cyrillic"
            elif 0x0370 <= code_point <= 0x03FF:
                return "Greek"
            
            return "Latin"
            
        except Exception:
            return "Latin"
    
    def normalize_text(self, text: str) -> str:
        """Normalize text for consistent processing"""
        if not text:
            return ""
        
        # Normalize Unicode to NFC form
        normalized = unicodedata.normalize('NFC', text)
        
        # Remove or replace problematic characters
        # Remove zero-width characters except ZWJ which is needed for Arabic
        cleaned = ""
        for char in normalized:
            code_point = ord(char)
            if code_point in (0x200B, 0x200C, 0x200E, 0x200F, 0x202A, 0x202B, 0x202C, 0x202D, 0x202E):
                # Skip most zero-width characters except ZWJ (0x200D)
                continue
            cleaned += char
        
        return cleaned
    
    def measure_text_width(self, text: str, font_name: str, font_size: int) -> float:
        """Measure the width of text in points"""
        try:
            from reportlab.pdfbase import pdfmetrics
            
            # Process text first
            processed_text, actual_font, is_rtl = self.process_text(text, font_name)
            
            # Get font metrics
            font = pdfmetrics.getFont(actual_font)
            
            # Calculate width
            width = 0
            for char in processed_text:
                try:
                    char_width = font.face.getCharWidth(ord(char))
                    width += char_width
                except (AttributeError, KeyError):
                    # Fallback to average character width
                    width += 600  # Approximate width in font units
            
            # Convert from font units to points
            return (width * font_size) / 1000.0
            
        except Exception as e:
            logger.warning(f"Failed to measure text width: {e}")
            # Fallback calculation
            return len(text) * font_size * 0.6
    
    def wrap_text(self, text: str, max_width: float, font_name: str, font_size: int) -> List[str]:
        """Wrap text to fit within specified width"""
        if not text:
            return []
        
        words = text.split()
        lines = []
        current_line = ""
        
        for word in words:
            test_line = f"{current_line} {word}".strip()
            line_width = self.measure_text_width(test_line, font_name, font_size)
            
            if line_width <= max_width:
                current_line = test_line
            else:
                if current_line:
                    lines.append(current_line)
                    current_line = word
                else:
                    # Word is too long, break it
                    lines.extend(self._break_long_word(word, max_width, font_name, font_size))
                    current_line = ""
        
        if current_line:
            lines.append(current_line)
        
        return lines
    
    def _break_long_word(self, word: str, max_width: float, font_name: str, font_size: int) -> List[str]:
        """Break a long word that doesn't fit on a line"""
        if not word:
            return []
        
        lines = []
        current_part = ""
        
        for char in word:
            test_part = current_part + char
            part_width = self.measure_text_width(test_part, font_name, font_size)
            
            if part_width <= max_width:
                current_part = test_part
            else:
                if current_part:
                    lines.append(current_part)
                current_part = char
        
        if current_part:
            lines.append(current_part)
        
        return lines


# Global text processor instance
text_processor = TextProcessor()
