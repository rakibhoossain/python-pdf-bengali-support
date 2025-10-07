"""
Tests for text processing utilities
"""

import pytest
from src.utils.text_utils import TextProcessor
from src.utils.arabic_reshaper import reshape_text, is_rtl_text


class TestTextProcessor:
    """Test text processor functionality"""
    
    def setup_method(self):
        """Setup test environment"""
        self.processor = TextProcessor()
    
    def test_process_text_basic(self):
        """Test basic text processing"""
        text = "Hello World"
        processed_text, font_name, is_rtl = self.processor.process_text(text)
        
        assert processed_text == text
        assert font_name is not None
        assert is_rtl is False
    
    def test_process_rtl_text(self):
        """Test RTL text processing"""
        arabic_text = "مرحبا بالعالم"
        processed_text, font_name, is_rtl = self.processor.process_text(arabic_text)
        
        assert processed_text is not None
        assert font_name is not None
        assert is_rtl is True
    
    def test_is_rtl_text_detection(self):
        """Test RTL text detection"""
        # Arabic text should be RTL
        assert self.processor.is_rtl_text("مرحبا بالعالم") is True
        
        # Hebrew text should be RTL
        assert self.processor.is_rtl_text("שלום עולם") is True
        
        # English text should be LTR
        assert self.processor.is_rtl_text("Hello World") is False
        
        # Mixed text with English should be LTR
        assert self.processor.is_rtl_text("Hello مرحبا") is False
    
    def test_split_text_by_script(self):
        """Test text splitting by script"""
        mixed_text = "Hello مرحبا 世界"
        segments = self.processor.split_text_by_script(mixed_text)
        
        assert len(segments) > 0
        assert all(isinstance(segment, tuple) for segment in segments)
        assert all(len(segment) == 2 for segment in segments)
    
    def test_normalize_text(self):
        """Test text normalization"""
        # Test with various Unicode forms
        text_with_diacritics = "café"
        normalized = self.processor.normalize_text(text_with_diacritics)
        
        assert normalized is not None
        assert isinstance(normalized, str)
    
    def test_measure_text_width(self):
        """Test text width measurement"""
        text = "Hello World"
        width = self.processor.measure_text_width(text, "Helvetica", 12)
        
        assert width > 0
        assert isinstance(width, float)
    
    def test_wrap_text(self):
        """Test text wrapping"""
        long_text = "This is a very long text that should be wrapped into multiple lines"
        max_width = 100  # points
        
        lines = self.processor.wrap_text(long_text, max_width, "Helvetica", 12)
        
        assert len(lines) > 1
        assert all(isinstance(line, str) for line in lines)
    
    def test_multilingual_text_processing(self):
        """Test processing of multilingual text"""
        test_cases = [
            ("English", "Hello World"),
            ("Arabic", "مرحبا بالعالم"),
            ("Chinese", "你好世界"),
            ("Bengali", "হ্যালো ওয়ার্ল্ড"),
            ("Russian", "Привет мир"),
            ("Greek", "Γεια σου κόσμε"),
            ("Hebrew", "שלום עולם"),
            ("Thai", "สวัสดีชาวโลก"),
            ("Japanese", "こんにちは世界"),
            ("Korean", "안녕하세요 세계"),
        ]
        
        for language, text in test_cases:
            processed_text, font_name, is_rtl = self.processor.process_text(text)
            
            # Should not raise exceptions
            assert processed_text is not None
            assert font_name is not None
            assert isinstance(is_rtl, bool)


class TestArabicReshaper:
    """Test Arabic text reshaping functionality"""
    
    def test_reshape_text_arabic(self):
        """Test Arabic text reshaping"""
        arabic_text = "مرحبا"
        reshaped = reshape_text(arabic_text)
        
        assert reshaped is not None
        assert isinstance(reshaped, str)
    
    def test_is_rtl_text_detection(self):
        """Test RTL text detection"""
        # Arabic
        assert is_rtl_text("مرحبا") is True
        
        # Hebrew
        assert is_rtl_text("שלום") is True
        
        # English
        assert is_rtl_text("Hello") is False
        
        # Numbers
        assert is_rtl_text("123") is False
        
        # Empty string
        assert is_rtl_text("") is False
    
    def test_mixed_direction_text(self):
        """Test mixed direction text handling"""
        # Arabic with English
        mixed_text = "Hello مرحبا"
        reshaped = reshape_text(mixed_text)
        
        assert reshaped is not None
        
        # Should not be considered RTL due to English
        assert is_rtl_text(mixed_text) is False


@pytest.mark.asyncio
class TestTextProcessorAsync:
    """Test async text processor functionality"""
    
    def setup_method(self):
        """Setup test environment"""
        self.processor = TextProcessor()
    
    async def test_concurrent_text_processing(self):
        """Test concurrent text processing"""
        import asyncio
        
        texts = [
            "Hello World",
            "مرحبا بالعالم",
            "你好世界",
            "হ্যালো ওয়ার্ল্ড",
            "Здравствуй мир",
            "Γεια σου κόσμε",
            "שלום עולם",
            "สวัสดีชาวโลก",
            "こんにちは世界",
            "안녕하세요 세계",
        ]
        
        # Process texts concurrently
        tasks = [
            asyncio.create_task(
                asyncio.to_thread(self.processor.process_text, text)
            )
            for text in texts
        ]
        
        results = await asyncio.gather(*tasks)
        
        # All should return valid results
        for result in results:
            assert len(result) == 3  # (processed_text, font_name, is_rtl)
            processed_text, font_name, is_rtl = result
            assert processed_text is not None
            assert font_name is not None
            assert isinstance(is_rtl, bool)
