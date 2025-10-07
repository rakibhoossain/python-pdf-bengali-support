"""
Font management system for multi-language PDF generation
Handles font detection, caching, and Unicode support
"""

import os
import logging
import unicodedata
from typing import Dict, List, Optional, Set, Tuple
from functools import lru_cache
from pathlib import Path

from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.fonts import addMapping

from src.core.config import settings

logger = logging.getLogger(__name__)


class FontManager:
    """Manages fonts for multi-language PDF generation"""
    
    def __init__(self):
        self.font_cache: Dict[str, TTFont] = {}
        self.font_mappings: Dict[str, str] = {}
        self.unicode_ranges: Dict[str, Set[Tuple[int, int]]] = {}
        self._initialize_fonts()
    
    def _initialize_fonts(self):
        """Initialize font system with project fonts only"""
        try:
            self._register_project_fonts()
            self._setup_font_mappings()
            logger.info(f"Font system initialized with {len(self.font_cache)} fonts")
        except Exception as e:
            logger.error(f"Failed to initialize font system: {e}")
            self._setup_fallback_fonts()
    
    def _register_project_fonts(self):
        """Register fonts from project fonts directory only"""
        project_fonts_path = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), "fonts")

        if os.path.exists(project_fonts_path):
            logger.info(f"Loading fonts from project directory: {project_fonts_path}")
            self._scan_font_directory(project_fonts_path)
        else:
            logger.warning(f"Project fonts directory not found: {project_fonts_path}")
            self._setup_fallback_fonts()
    

    
    def _scan_font_directory(self, directory: str):
        """Scan directory for font files"""
        try:
            for root, dirs, files in os.walk(directory):
                for file in files:
                    if file.lower().endswith(('.ttf', '.otf', '.ttc')):
                        font_path = os.path.join(root, file)
                        self._register_font_file(font_path)
        except Exception as e:
            logger.warning(f"Failed to scan font directory {directory}: {e}")
    
    def _register_font_file(self, font_path: str):
        """Register a single font file"""
        try:
            font_name = os.path.splitext(os.path.basename(font_path))[0]

            # Skip if already registered
            if font_name in self.font_cache:
                return

            # Try to register the font with ReportLab
            try:
                # Special handling for TTC files - try to use them but fall back if they fail
                if font_path.lower().endswith('.ttc'):
                    logger.info(f"Attempting to register TTC font: {font_name}")
                    # TTC files may work for some characters, let's try
                    font = TTFont(font_name, font_path)
                else:
                    # TTF and OTF files
                    font = TTFont(font_name, font_path)
                pdfmetrics.registerFont(font)
                self.font_cache[font_name] = font
                self._analyze_font_unicode_support(font_name, font_path)
                logger.info(f"Successfully registered font: {font_name}")

            except Exception as e:
                logger.warning(f"Failed to register font {font_name}: {e}")
                # For TTC files, this is expected - just skip
                if font_path.lower().endswith('.ttc'):
                    logger.info(f"TTC font {font_name} skipped due to ReportLab limitations")
                return

        except Exception as e:
            logger.warning(f"Failed to register font {font_path}: {e}")
    
    def _register_font_variants(self, base_name: str, font_files: List[str]):
        """Register font variants (regular, bold, italic, etc.)"""
        font_paths = []
        
        # Search for font files in common locations
        search_paths = [
            "/usr/share/fonts/truetype/noto",
            "/usr/share/fonts/noto",
            "/System/Library/Fonts/Noto",
            settings.FONTS_PATH,
        ]
        
        for font_file in font_files:
            for search_path in search_paths:
                font_path = os.path.join(search_path, font_file)
                if os.path.exists(font_path):
                    font_paths.append(font_path)
                    break
        
        if font_paths:
            self._register_font_file(font_paths[0])
    
    def _analyze_font_unicode_support(self, font_name: str, font_path: str):
        """Analyze which Unicode ranges a font supports"""
        try:
            # This is a simplified analysis
            # In a production system, you'd use fonttools to read the cmap table
            unicode_ranges = set()
            
            # Basic Latin
            unicode_ranges.add((0x0000, 0x007F))
            
            # Detect script support based on font name
            font_name_lower = font_name.lower()
            
            if 'arabic' in font_name_lower:
                unicode_ranges.add((0x0600, 0x06FF))  # Arabic
                unicode_ranges.add((0x0750, 0x077F))  # Arabic Supplement
            
            if 'cjk' in font_name_lower or 'chinese' in font_name_lower:
                unicode_ranges.add((0x4E00, 0x9FFF))  # CJK Unified Ideographs
                unicode_ranges.add((0x3400, 0x4DBF))  # CJK Extension A
            
            if 'devanagari' in font_name_lower or 'hindi' in font_name_lower:
                unicode_ranges.add((0x0900, 0x097F))  # Devanagari
            
            if 'bengali' in font_name_lower:
                unicode_ranges.add((0x0980, 0x09FF))  # Bengali
            
            if 'thai' in font_name_lower:
                unicode_ranges.add((0x0E00, 0x0E7F))  # Thai
            
            if 'hebrew' in font_name_lower:
                unicode_ranges.add((0x0590, 0x05FF))  # Hebrew
            
            # Extended Latin for European languages
            if 'sans' in font_name_lower or 'serif' in font_name_lower:
                unicode_ranges.add((0x0080, 0x00FF))  # Latin-1 Supplement
                unicode_ranges.add((0x0100, 0x017F))  # Latin Extended-A
                unicode_ranges.add((0x0180, 0x024F))  # Latin Extended-B
                unicode_ranges.add((0x1E00, 0x1EFF))  # Latin Extended Additional
            
            self.unicode_ranges[font_name] = unicode_ranges
            
        except Exception as e:
            logger.warning(f"Failed to analyze Unicode support for {font_name}: {e}")
    
    def _setup_font_mappings(self):
        """Setup font family mappings"""
        # Map generic font families to specific fonts
        font_families = {
            'sans-serif': ['NotoSans-Regular', 'DejaVuSans', 'Arial', 'Helvetica'],
            'serif': ['NotoSerif-Regular', 'DejaVuSerif', 'Times-Roman', 'Times'],
            'monospace': ['NotoSansMono-Regular', 'DejaVuSansMono', 'Courier'],
            'arabic': ['NotoSansArabic-Regular', 'NotoSans-Regular'],
            'cjk': ['NotoSansKR-Regular', 'NotoSansJP-Regular', 'NotoSansCJK-Regular', 'NotoSans-Regular'],
            'korean': ['NotoSansKR-Regular', 'NotoSans-Regular'],
            'japanese': ['NotoSansJP-Regular', 'NotoSans-Regular'],
            'devanagari': ['NotoSansDevanagari-Regular', 'NotoSans-Regular'],
            'bengali': ['NotoSansBengali-Regular', 'NotoSans-Regular'],
            'thai': ['NotoSansThai-Regular', 'NotoSans-Regular'],
            'hebrew': ['NotoSansHebrew-Regular', 'NotoSans-Regular'],
        }
        
        for family, fonts in font_families.items():
            for font_name in fonts:
                if font_name in self.font_cache:
                    self.font_mappings[family] = font_name
                    break
        
        # Setup ReportLab font mappings
        self._setup_reportlab_mappings()
    
    def _setup_reportlab_mappings(self):
        """Setup ReportLab font family mappings"""
        try:
            # Map font families for ReportLab
            if 'sans-serif' in self.font_mappings:
                base_font = self.font_mappings['sans-serif']
                addMapping('Helvetica', 0, 0, base_font)  # Normal
                
                # Try to find bold variant
                bold_font = base_font.replace('-Regular', '-Bold')
                if bold_font in self.font_cache:
                    addMapping('Helvetica', 1, 0, bold_font)  # Bold
                
        except Exception as e:
            logger.warning(f"Failed to setup ReportLab mappings: {e}")
    
    def _setup_fallback_fonts(self):
        """Setup minimal fallback fonts if font discovery fails"""
        logger.warning("Setting up fallback fonts")
        
        # Use ReportLab's built-in fonts as fallback
        fallback_fonts = ['Helvetica', 'Times-Roman', 'Courier']
        
        for font_name in fallback_fonts:
            self.font_mappings[font_name.lower()] = font_name
    
    @lru_cache(maxsize=1000)
    def detect_font_for_text(self, text: str) -> str:
        """Detect the best font for given text based on Unicode characters"""
        if not text:
            return self.get_default_font()
        
        # Analyze text characters
        char_scripts = set()
        for char in text:
            if char.isspace() or char.isascii():
                continue
            
            script = self._get_character_script(char)
            if script:
                char_scripts.add(script)
        
        # Find best font for detected scripts
        if 'ARABIC' in char_scripts:
            return self.font_mappings.get('arabic', self.get_default_font())
        elif 'HANGUL' in char_scripts:
            return self.font_mappings.get('korean', self.get_default_font())
        elif 'HIRAGANA' in char_scripts or 'KATAKANA' in char_scripts:
            return self.font_mappings.get('japanese', self.get_default_font())
        elif 'CJK' in char_scripts:
            # For pure CJK ideographs, prefer Japanese font as it has better coverage
            return self.font_mappings.get('japanese', self.get_default_font())
        elif 'DEVANAGARI' in char_scripts:
            return self.font_mappings.get('devanagari', self.get_default_font())
        elif 'BENGALI' in char_scripts:
            return self.font_mappings.get('bengali', self.get_default_font())
        elif 'THAI' in char_scripts:
            return self.font_mappings.get('thai', self.get_default_font())
        elif 'HEBREW' in char_scripts:
            return self.font_mappings.get('hebrew', self.get_default_font())
        
        return self.get_default_font()
    
    def _get_character_script(self, char: str) -> Optional[str]:
        """Get the Unicode script for a character"""
        try:
            name = unicodedata.name(char)
            if name:
                script = name.split()[0].upper()
                return script
            return None
        except ValueError:
            # Character has no Unicode name
            code_point = ord(char)

            # Manual script detection for common ranges
            if 0x0600 <= code_point <= 0x06FF or 0x0750 <= code_point <= 0x077F:
                return 'ARABIC'
            elif 0xAC00 <= code_point <= 0xD7AF:  # Korean Hangul Syllables
                return 'HANGUL'
            elif 0x1100 <= code_point <= 0x11FF:  # Korean Hangul Jamo
                return 'HANGUL'
            elif 0x4E00 <= code_point <= 0x9FFF:
                return 'CJK'
            elif 0x0900 <= code_point <= 0x097F:
                return 'DEVANAGARI'
            elif 0x0980 <= code_point <= 0x09FF:
                return 'BENGALI'
            elif 0x0E00 <= code_point <= 0x0E7F:
                return 'THAI'
            elif 0x0590 <= code_point <= 0x05FF:
                return 'HEBREW'
            elif 0x3040 <= code_point <= 0x309F:
                return 'HIRAGANA'
            elif 0x30A0 <= code_point <= 0x30FF:
                return 'KATAKANA'
            
            return None
    
    def get_default_font(self) -> str:
        """Get the default font"""
        return self.font_mappings.get('sans-serif', 'Helvetica')
    
    def get_available_fonts(self) -> List[str]:
        """Get list of all available fonts"""
        return list(self.font_cache.keys())
    
    def font_supports_text(self, font_name: str, text: str) -> bool:
        """Check if a font supports all characters in the text"""
        if font_name not in self.unicode_ranges:
            return False
        
        font_ranges = self.unicode_ranges[font_name]
        
        for char in text:
            code_point = ord(char)
            supported = any(start <= code_point <= end for start, end in font_ranges)
            if not supported and not char.isascii():
                return False
        
        return True


# Global font manager instance
font_manager = FontManager()
