"""
Tests for currency formatting functionality
"""

import pytest
from decimal import Decimal
from datetime import date, datetime
from src.utils.currency_formatter import CurrencyFormatter, LocaleManager


class TestCurrencyFormatter:
    """Test currency formatter functionality"""
    
    def setup_method(self):
        """Setup test environment"""
        self.formatter = CurrencyFormatter()
    
    def test_format_currency_amount_usd(self):
        """Test USD currency formatting"""
        amount = Decimal('1234.56')
        formatted = self.formatter.format_currency_amount(amount, 'USD')
        
        assert '$' in formatted
        assert '1,234.56' in formatted or '1234.56' in formatted
    
    def test_format_currency_amount_eur(self):
        """Test EUR currency formatting"""
        amount = Decimal('1234.56')
        formatted = self.formatter.format_currency_amount(amount, 'EUR')
        
        assert '€' in formatted or 'EUR' in formatted
    
    def test_format_currency_amount_jpy(self):
        """Test JPY currency formatting (no decimals)"""
        amount = Decimal('1234')
        formatted = self.formatter.format_currency_amount(amount, 'JPY')
        
        assert '¥' in formatted or 'JPY' in formatted
        # JPY should not have decimal places
        assert '.00' not in formatted
    
    def test_format_currency_with_locale(self):
        """Test currency formatting with specific locale"""
        amount = Decimal('1234.56')
        
        # Test with German locale for EUR
        formatted = self.formatter.format_currency_amount(amount, 'EUR', 'de_DE')
        assert formatted is not None
        
        # Test with US locale for USD
        formatted = self.formatter.format_currency_amount(amount, 'USD', 'en_US')
        assert formatted is not None
    
    def test_fallback_currency_format(self):
        """Test fallback currency formatting"""
        amount = Decimal('1234.56')
        
        # Test with unknown currency
        formatted = self.formatter._fallback_currency_format(amount, 'XYZ')
        assert 'XYZ' in formatted
        assert '1,234.56' in formatted
    
    def test_format_number(self):
        """Test number formatting"""
        number = Decimal('1234567.89')
        formatted = self.formatter.format_number(number)
        
        assert formatted is not None
        assert isinstance(formatted, str)
    
    def test_number_to_words_english(self):
        """Test number to words conversion in English"""
        amount = Decimal('123.45')
        words = self.formatter.number_to_words(amount, 'USD', 'en_US')
        
        assert 'one hundred' in words.lower()
        assert 'twenty' in words.lower()
        assert 'three' in words.lower()
    
    def test_number_to_words_different_languages(self):
        """Test number to words in different languages"""
        amount = Decimal('100.00')
        
        # Test different languages
        languages = ['en_US', 'es_ES', 'fr_FR', 'de_DE']
        
        for locale in languages:
            words = self.formatter.number_to_words(amount, 'USD', locale)
            assert words is not None
            assert isinstance(words, str)
            assert len(words) > 0
    
    def test_format_date_locale(self):
        """Test date formatting with locale"""
        test_date = date(2024, 1, 15)
        
        formatted = self.formatter.format_date_locale(test_date, 'en_US')
        assert formatted is not None
        
        formatted = self.formatter.format_date_locale(test_date, 'de_DE')
        assert formatted is not None
    
    def test_format_datetime_locale(self):
        """Test datetime formatting with locale"""
        test_datetime = datetime(2024, 1, 15, 14, 30, 0)
        
        formatted = self.formatter.format_datetime_locale(test_datetime, 'en_US')
        assert formatted is not None
        
        formatted = self.formatter.format_datetime_locale(test_datetime, 'de_DE')
        assert formatted is not None
    
    def test_get_currency_info(self):
        """Test getting currency information"""
        info = self.formatter.get_currency_info('USD')
        
        assert info['code'] == 'USD'
        assert info['symbol'] == '$'
        assert info['default_locale'] == 'en_US'
        assert info['decimal_places'] == 2
    
    def test_get_decimal_places(self):
        """Test getting decimal places for different currencies"""
        # Standard currencies (2 decimal places)
        assert self.formatter._get_decimal_places('USD') == 2
        assert self.formatter._get_decimal_places('EUR') == 2
        
        # No decimal places
        assert self.formatter._get_decimal_places('JPY') == 0
        assert self.formatter._get_decimal_places('KRW') == 0
        
        # Three decimal places
        assert self.formatter._get_decimal_places('BHD') == 3
        assert self.formatter._get_decimal_places('KWD') == 3
    
    def test_detect_locale_from_currency(self):
        """Test locale detection from currency"""
        assert self.formatter.detect_locale_from_currency('USD') == 'en_US'
        assert self.formatter.detect_locale_from_currency('EUR') == 'de_DE'
        assert self.formatter.detect_locale_from_currency('JPY') == 'ja_JP'
        assert self.formatter.detect_locale_from_currency('XYZ') == 'en_US'  # fallback
    
    def test_get_supported_currencies(self):
        """Test getting supported currencies"""
        currencies = self.formatter.get_supported_currencies()
        
        assert isinstance(currencies, list)
        assert 'USD' in currencies
        assert 'EUR' in currencies
        assert 'GBP' in currencies
    
    def test_get_supported_locales(self):
        """Test getting supported locales"""
        locales = self.formatter.get_supported_locales()
        
        assert isinstance(locales, list)
        assert 'en_US' in locales
        assert 'de_DE' in locales


class TestLocaleManager:
    """Test locale manager functionality"""
    
    def setup_method(self):
        """Setup test environment"""
        self.manager = LocaleManager()
    
    def test_is_rtl_locale(self):
        """Test RTL locale detection"""
        # Arabic locales should be RTL
        assert self.manager.is_rtl_locale('ar_SA') is True
        assert self.manager.is_rtl_locale('ar_EG') is True
        
        # Hebrew locales should be RTL
        assert self.manager.is_rtl_locale('he_IL') is True
        
        # English locales should be LTR
        assert self.manager.is_rtl_locale('en_US') is False
        assert self.manager.is_rtl_locale('en_GB') is False
    
    def test_get_text_direction(self):
        """Test text direction detection"""
        assert self.manager.get_text_direction('ar_SA') == 'rtl'
        assert self.manager.get_text_direction('he_IL') == 'rtl'
        assert self.manager.get_text_direction('en_US') == 'ltr'
        assert self.manager.get_text_direction('de_DE') == 'ltr'
    
    def test_get_language_name(self):
        """Test getting language names"""
        assert self.manager.get_language_name('en_US') == 'English'
        assert self.manager.get_language_name('ar_SA') == 'العربية'
        assert self.manager.get_language_name('zh_CN') == '中文'
        assert self.manager.get_language_name('ja_JP') == '日本語'
    
    def test_format_address_locale(self):
        """Test locale-specific address formatting"""
        address_parts = {
            'street': '123 Main St',
            'city': 'New York',
            'country': 'USA'
        }
        
        # LTR formatting
        formatted_ltr = self.manager.format_address_locale(address_parts, 'en_US')
        assert 'Main St' in formatted_ltr
        
        # RTL formatting
        formatted_rtl = self.manager.format_address_locale(address_parts, 'ar_SA')
        assert 'Main St' in formatted_rtl
    
    def test_get_decimal_separator(self):
        """Test getting decimal separator for locale"""
        # US uses period
        separator = self.manager.get_decimal_separator('en_US')
        assert separator == '.'
        
        # Some European locales use comma (fallback to period if not detected)
        separator = self.manager.get_decimal_separator('de_DE')
        assert separator in ['.', ',']
    
    def test_get_thousands_separator(self):
        """Test getting thousands separator for locale"""
        # US uses comma
        separator = self.manager.get_thousands_separator('en_US')
        assert separator == ','
        
        # Some European locales use period or space (fallback to comma if not detected)
        separator = self.manager.get_thousands_separator('de_DE')
        assert separator in [',', '.', ' ']


@pytest.mark.parametrize("amount,currency,expected_symbol", [
    (Decimal('100.00'), 'USD', '$'),
    (Decimal('100.00'), 'EUR', '€'),
    (Decimal('100.00'), 'GBP', '£'),
    (Decimal('100'), 'JPY', '¥'),
])
def test_currency_symbols(amount, currency, expected_symbol):
    """Test currency symbols are correctly applied"""
    formatter = CurrencyFormatter()
    formatted = formatter.format_currency_amount(amount, currency)
    
    # Should contain the expected symbol or currency code
    assert expected_symbol in formatted or currency in formatted
