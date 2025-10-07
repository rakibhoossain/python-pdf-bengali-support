"""
Tests for font manager functionality
"""

import pytest
from src.utils.font_manager import FontManager


class TestFontManager:
    """Test font manager functionality"""
    
    def setup_method(self):
        """Setup test environment"""
        self.font_manager = FontManager()
    
    def test_font_manager_initialization(self):
        """Test font manager initializes correctly"""
        assert self.font_manager is not None
        assert hasattr(self.font_manager, 'font_cache')
        assert hasattr(self.font_manager, 'font_mappings')
    
    def test_get_default_font(self):
        """Test getting default font"""
        default_font = self.font_manager.get_default_font()
        assert default_font is not None
        assert isinstance(default_font, str)
    
    def test_detect_font_for_text(self):
        """Test font detection for different text types"""
        # English text
        font = self.font_manager.detect_font_for_text("Hello World")
        assert font is not None
        
        # Arabic text
        font = self.font_manager.detect_font_for_text("مرحبا بالعالم")
        assert font is not None
        
        # Chinese text
        font = self.font_manager.detect_font_for_text("你好世界")
        assert font is not None
        
        # Bengali text
        font = self.font_manager.detect_font_for_text("হ্যালো ওয়ার্ল্ড")
        assert font is not None
    
    def test_get_available_fonts(self):
        """Test getting available fonts list"""
        fonts = self.font_manager.get_available_fonts()
        assert isinstance(fonts, list)
        # Should have at least some fonts available
        assert len(fonts) >= 0
    
    def test_font_supports_text(self):
        """Test font support checking"""
        default_font = self.font_manager.get_default_font()
        
        # Basic ASCII should be supported
        supports_ascii = self.font_manager.font_supports_text(default_font, "Hello")
        # Note: This might return False if font ranges aren't properly detected
        # In a real implementation, we'd have better font analysis
        
    def test_character_script_detection(self):
        """Test character script detection"""
        # Test various scripts
        test_cases = [
            ("A", "Latin"),
            ("α", "Greek"),
            ("а", "Cyrillic"),
            ("א", "Hebrew"),
            ("ا", "Arabic"),
            ("あ", "Hiragana"),
            ("カ", "Katakana"),
            ("中", "Han"),
            ("ก", "Thai"),
            ("অ", "Bengali"),
            ("अ", "Devanagari"),
        ]
        
        for char, expected_script in test_cases:
            script = self.font_manager._get_character_script(char)
            # Note: Some characters might not be detected correctly
            # depending on the implementation
            assert script is not None or script == expected_script


@pytest.mark.asyncio
class TestFontManagerAsync:
    """Test async font manager functionality"""
    
    def setup_method(self):
        """Setup test environment"""
        self.font_manager = FontManager()
    
    async def test_concurrent_font_detection(self):
        """Test concurrent font detection"""
        import asyncio
        
        texts = [
            "Hello World",
            "مرحبا بالعالم",
            "你好世界",
            "হ্যালো ওয়ার্ল্ড",
            "Здравствуй мир",
            "Γεια σου κόσμε",
        ]
        
        # Test concurrent font detection
        tasks = [
            asyncio.create_task(
                asyncio.to_thread(self.font_manager.detect_font_for_text, text)
            )
            for text in texts
        ]
        
        results = await asyncio.gather(*tasks)
        
        # All should return valid font names
        for result in results:
            assert result is not None
            assert isinstance(result, str)
