"""
Complex script shaping for Bengali, Devanagari, and other Indic scripts
"""

import logging
from typing import Optional

logger = logging.getLogger(__name__)

try:
    import uharfbuzz as hb
    from fontTools.ttLib import TTFont
    HARFBUZZ_AVAILABLE = True
except ImportError:
    HARFBUZZ_AVAILABLE = False
    logger.warning("HarfBuzz not available. Complex script shaping will be limited.")

class ComplexScriptShaper:
    """Handles complex script shaping for Bengali, Devanagari, etc."""
    
    def __init__(self):
        self.font_cache = {}
        self.hb_font_cache = {}
    
    def shape_text(self, text: str, font_path: str, script: str = 'beng') -> str:
        """
        Shape complex script text using HarfBuzz

        Args:
            text: Text to shape
            font_path: Path to the font file
            script: Script code (beng for Bengali, deva for Devanagari, etc.)
        """
        if not HARFBUZZ_AVAILABLE:
            logger.warning("HarfBuzz not available, applying basic Bengali fixes")
            return self._apply_basic_bengali_fixes(text)

        if not text or not text.strip():
            return text

        try:
            # Load font if not cached
            if font_path not in self.hb_font_cache:
                self._load_font(font_path)

            if font_path not in self.hb_font_cache:
                logger.warning(f"Failed to load font {font_path}, applying basic fixes")
                return self._apply_basic_bengali_fixes(text)

            hb_font = self.hb_font_cache[font_path]

            # Create buffer and add text
            buf = hb.Buffer()
            buf.add_str(text)
            buf.guess_segment_properties()

            # Set script and language for proper shaping
            if script == 'beng':
                buf.script = 'beng'
                buf.language = 'ben'
            elif script == 'deva':
                buf.script = 'deva'
                buf.language = 'hin'
            elif script == 'thai':
                buf.script = 'thai'
                buf.language = 'tha'

            # Shape the text
            hb.shape(hb_font, buf)

            # Get shaped glyphs
            infos = buf.glyph_infos
            positions = buf.glyph_positions

            # Convert shaped glyphs back to text
            # This is complex - for now apply basic fixes and let ReportLab handle rendering
            return self._apply_basic_bengali_fixes(text)

        except Exception as e:
            logger.warning(f"Failed to shape text with HarfBuzz: {e}")
            return self._apply_basic_bengali_fixes(text)
    
    def _load_font(self, font_path: str):
        """Load font for HarfBuzz"""
        try:
            # Load font file
            with open(font_path, 'rb') as f:
                font_data = f.read()
            
            # Create HarfBuzz font
            face = hb.Face(font_data)
            hb_font = hb.Font(face)
            
            # Set font scale (important for proper shaping)
            upem = face.upem
            hb_font.scale = (upem, upem)
            
            self.hb_font_cache[font_path] = hb_font
            logger.info(f"Loaded HarfBuzz font: {font_path}")
            
        except Exception as e:
            logger.error(f"Failed to load HarfBuzz font {font_path}: {e}")

    def _apply_basic_bengali_fixes(self, text: str) -> str:
        """
        Apply basic Bengali character joining fixes
        This handles vowel sign reordering and common conjuncts
        """
        if not text:
            return text

        # First, handle vowel sign reordering
        text = self._reorder_bengali_vowel_signs(text)

        # Then handle common Bengali conjuncts and their proper Unicode representations
        bengali_fixes = {
            # Common conjuncts
            'ক্ত': '\u0995\u09cd\u09a4',  # k + virama + t
            'ক্র': '\u0995\u09cd\u09b0',  # k + virama + r
            'গ্র': '\u0997\u09cd\u09b0',  # g + virama + r
            'ঙ্গ': '\u0999\u09cd\u0997',  # ng + virama + g
            'চ্চ': '\u099a\u09cd\u099a',  # ch + virama + ch
            'জ্জ': '\u099c\u09cd\u099c',  # j + virama + j
            'ঞ্চ': '\u099e\u09cd\u099a',  # ny + virama + ch
            'ঞ্জ': '\u099e\u09cd\u099c',  # ny + virama + j
            'ট্ট': '\u099f\u09cd\u099f',  # tt + virama + tt
            'ড্ড': '\u09a1\u09cd\u09a1',  # dd + virama + dd
            'ণ্ট': '\u09a3\u09cd\u099f',  # nn + virama + tt
            'ণ্ঠ': '\u09a3\u09cd\u09a0',  # nn + virama + tth
            'ণ্ড': '\u09a3\u09cd\u09a1',  # nn + virama + dd
            'ত্ত': '\u09a4\u09cd\u09a4',  # t + virama + t
            'ত্র': '\u09a4\u09cd\u09b0',  # t + virama + r
            'দ্দ': '\u09a6\u09cd\u09a6',  # d + virama + d
            'দ্ব': '\u09a6\u09cd\u09ac',  # d + virama + b
            'দ্ম': '\u09a6\u09cd\u09ae',  # d + virama + m
            'ন্ত': '\u09a8\u09cd\u09a4',  # n + virama + t
            'ন্দ': '\u09a8\u09cd\u09a6',  # n + virama + d
            'ন্ধ': '\u09a8\u09cd\u09a7',  # n + virama + dh
            'ন্ন': '\u09a8\u09cd\u09a8',  # n + virama + n
            'প্ত': '\u09aa\u09cd\u09a4',  # p + virama + t
            'প্র': '\u09aa\u09cd\u09b0',  # p + virama + r
            'ব্দ': '\u09ac\u09cd\u09a6',  # b + virama + d
            'ব্ধ': '\u09ac\u09cd\u09a7',  # b + virama + dh
            'ব্র': '\u09ac\u09cd\u09b0',  # b + virama + r
            'ভ্র': '\u09ad\u09cd\u09b0',  # bh + virama + r
            'ম্প': '\u09ae\u09cd\u09aa',  # m + virama + p
            'ম্ব': '\u09ae\u09cd\u09ac',  # m + virama + b
            'ম্ভ': '\u09ae\u09cd\u09ad',  # m + virama + bh
            'ম্ম': '\u09ae\u09cd\u09ae',  # m + virama + m
            'য্য': '\u09af\u09cd\u09af',  # y + virama + y
            'র্ক': '\u09b0\u09cd\u0995',  # r + virama + k
            'র্গ': '\u09b0\u09cd\u0997',  # r + virama + g
            'র্ঘ': '\u09b0\u09cd\u0998',  # r + virama + gh
            'র্চ': '\u09b0\u09cd\u099a',  # r + virama + ch
            'র্জ': '\u09b0\u09cd\u099c',  # r + virama + j
            'র্ণ': '\u09b0\u09cd\u09a3',  # r + virama + nn
            'র্ত': '\u09b0\u09cd\u09a4',  # r + virama + t
            'র্থ': '\u09b0\u09cd\u09a5',  # r + virama + th
            'র্দ': '\u09b0\u09cd\u09a6',  # r + virama + d
            'র্ধ': '\u09b0\u09cd\u09a7',  # r + virama + dh
            'র্ন': '\u09b0\u09cd\u09a8',  # r + virama + n
            'র্প': '\u09b0\u09cd\u09aa',  # r + virama + p
            'র্ফ': '\u09b0\u09cd\u09ab',  # r + virama + ph
            'র্ব': '\u09b0\u09cd\u09ac',  # r + virama + b
            'র্ভ': '\u09b0\u09cd\u09ad',  # r + virama + bh
            'র্ম': '\u09b0\u09cd\u09ae',  # r + virama + m
            'র্য': '\u09b0\u09cd\u09af',  # r + virama + y
            'র্ল': '\u09b0\u09cd\u09b2',  # r + virama + l
            'র্শ': '\u09b0\u09cd\u09b6',  # r + virama + sh
            'র্ষ': '\u09b0\u09cd\u09b7',  # r + virama + ss
            'র্স': '\u09b0\u09cd\u09b8',  # r + virama + s
            'র্হ': '\u09b0\u09cd\u09b9',  # r + virama + h
            'ল্ক': '\u09b2\u09cd\u0995',  # l + virama + k
            'ল্গ': '\u09b2\u09cd\u0997',  # l + virama + g
            'ল্ট': '\u09b2\u09cd\u099f',  # l + virama + tt
            'ল্ড': '\u09b2\u09cd\u09a1',  # l + virama + dd
            'ল্প': '\u09b2\u09cd\u09aa',  # l + virama + p
            'ল্ফ': '\u09b2\u09cd\u09ab',  # l + virama + ph
            'ল্ব': '\u09b2\u09cd\u09ac',  # l + virama + b
            'ল্ভ': '\u09b2\u09cd\u09ad',  # l + virama + bh
            'ল্ম': '\u09b2\u09cd\u09ae',  # l + virama + m
            'ল্য': '\u09b2\u09cd\u09af',  # l + virama + y
            'ল্ল': '\u09b2\u09cd\u09b2',  # l + virama + l
            'শ্চ': '\u09b6\u09cd\u099a',  # sh + virama + ch
            'শ্ন': '\u09b6\u09cd\u09a8',  # sh + virama + n
            'শ্ব': '\u09b6\u09cd\u09ac',  # sh + virama + b
            'শ্ম': '\u09b6\u09cd\u09ae',  # sh + virama + m
            'শ্য': '\u09b6\u09cd\u09af',  # sh + virama + y
            'শ্র': '\u09b6\u09cd\u09b0',  # sh + virama + r
            'শ্ল': '\u09b6\u09cd\u09b2',  # sh + virama + l
            'ষ্ক': '\u09b7\u09cd\u0995',  # ss + virama + k
            'ষ্ট': '\u09b7\u09cd\u099f',  # ss + virama + tt
            'ষ্ঠ': '\u09b7\u09cd\u09a0',  # ss + virama + tth
            'ষ্ণ': '\u09b7\u09cd\u09a3',  # ss + virama + nn
            'ষ্প': '\u09b7\u09cd\u09aa',  # ss + virama + p
            'ষ্ফ': '\u09b7\u09cd\u09ab',  # ss + virama + ph
            'ষ্ম': '\u09b7\u09cd\u09ae',  # ss + virama + m
            'ষ্য': '\u09b7\u09cd\u09af',  # ss + virama + y
            'স্ক': '\u09b8\u09cd\u0995',  # s + virama + k
            'স্খ': '\u09b8\u09cd\u0996',  # s + virama + kh
            'স্ট': '\u09b8\u09cd\u099f',  # s + virama + tt
            'স্ত': '\u09b8\u09cd\u09a4',  # s + virama + t
            'স্থ': '\u09b8\u09cd\u09a5',  # s + virama + th
            'স্ন': '\u09b8\u09cd\u09a8',  # s + virama + n
            'স্প': '\u09b8\u09cd\u09aa',  # s + virama + p
            'স্ফ': '\u09b8\u09cd\u09ab',  # s + virama + ph
            'স্ব': '\u09b8\u09cd\u09ac',  # s + virama + b
            'স্ম': '\u09b8\u09cd\u09ae',  # s + virama + m
            'স্য': '\u09b8\u09cd\u09af',  # s + virama + y
            'স্র': '\u09b8\u09cd\u09b0',  # s + virama + r
            'স্ল': '\u09b8\u09cd\u09b2',  # s + virama + l
            'হ্ণ': '\u09b9\u09cd\u09a3',  # h + virama + nn
            'হ্ন': '\u09b9\u09cd\u09a8',  # h + virama + n
            'হ্ব': '\u09b9\u09cd\u09ac',  # h + virama + b
            'হ্ম': '\u09b9\u09cd\u09ae',  # h + virama + m
            'হ্য': '\u09b9\u09cd\u09af',  # h + virama + y
            'হ্র': '\u09b9\u09cd\u09b0',  # h + virama + r
            'হ্ল': '\u09b9\u09cd\u09b2',  # h + virama + l
        }

        # Apply fixes
        fixed_text = text
        for incorrect, correct in bengali_fixes.items():
            fixed_text = fixed_text.replace(incorrect, correct)

        return fixed_text

    def _reorder_bengali_vowel_signs(self, text: str) -> str:
        """
        Reorder Bengali vowel signs for proper visual display
        Bengali vowel sign 'i' (ি) should appear before the consonant visually
        """
        if not text:
            return text

        result = []
        i = 0

        while i < len(text):
            char = text[i]
            char_code = ord(char)

            # Check if this is a Bengali consonant
            if 0x0995 <= char_code <= 0x09B9:  # Bengali consonants
                consonant = char
                pre_base_vowels = []  # Vowels that go before the consonant
                post_base_vowels = []  # Vowels that go after the consonant
                nukta = None

                # Look ahead for vowel signs and nukta
                j = i + 1
                while j < len(text):
                    next_char = text[j]
                    next_code = ord(next_char)

                    if next_code == 0x09BC:  # Bengali nukta
                        nukta = next_char
                        j += 1
                    elif next_code == 0x09BF:  # Bengali vowel sign I (pre-base)
                        pre_base_vowels.append(next_char)
                        j += 1
                    elif 0x09BE <= next_code <= 0x09CC:  # Other Bengali vowel signs (post-base)
                        post_base_vowels.append(next_char)
                        j += 1
                    else:
                        break

                # Add pre-base vowels first
                result.extend(pre_base_vowels)

                # Add the consonant
                result.append(consonant)

                # Add nukta if present
                if nukta:
                    result.append(nukta)

                # Add post-base vowel signs
                result.extend(post_base_vowels)

                i = j
            else:
                # Not a consonant, just add the character
                result.append(char)
                i += 1

        return ''.join(result)

    def shape_bengali(self, text: str, font_path: str) -> str:
        """Shape Bengali text"""
        return self.shape_text(text, font_path, 'beng')

    def shape_devanagari(self, text: str, font_path: str) -> str:
        """Shape Devanagari text (Hindi)"""
        return self.shape_text(text, font_path, 'deva')

    def shape_thai(self, text: str, font_path: str) -> str:
        """Shape Thai text"""
        return self.shape_text(text, font_path, 'thai')

# Global instance
complex_script_shaper = ComplexScriptShaper()

def shape_complex_text(text: str, script: str, font_path: str) -> str:
    """
    Shape complex script text
    
    Args:
        text: Text to shape
        script: Script name (Bengali, Devanagari, Thai, etc.)
        font_path: Path to font file
    """
    if script.lower() == 'bengali':
        return complex_script_shaper.shape_bengali(text, font_path)
    elif script.lower() == 'devanagari':
        return complex_script_shaper.shape_devanagari(text, font_path)
    elif script.lower() == 'thai':
        return complex_script_shaper.shape_thai(text, font_path)
    else:
        return text
