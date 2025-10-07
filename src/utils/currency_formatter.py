"""
Currency and number formatting utilities
Supports locale-aware formatting and number-to-words conversion
"""

import logging
from decimal import Decimal
from typing import Dict, Optional, Tuple
from babel.numbers import format_currency, format_decimal
from babel.dates import format_date, format_datetime
from babel.core import Locale
from num2words import num2words
from datetime import datetime, date

logger = logging.getLogger(__name__)


class CurrencyFormatter:
    """Handles currency and number formatting for different locales"""
    
    def __init__(self):
        self.locale_cache: Dict[str, Locale] = {}
        self.currency_symbols = {
            'USD': '$',
            'EUR': '€',
            'GBP': '£',
            'JPY': '¥',
            'CNY': '¥',
            'INR': '₹',
            'BRL': 'R$',
            'CAD': 'C$',
            'AUD': 'A$',
            'CHF': 'CHF',
            'SEK': 'kr',
            'NOK': 'kr',
            'DKK': 'kr',
            'PLN': 'zł',
            'CZK': 'Kč',
            'HUF': 'Ft',
            'RUB': '₽',
            'TRY': '₺',
            'ZAR': 'R',
            'MXN': '$',
            'ARS': '$',
            'CLP': '$',
            'COP': '$',
            'PEN': 'S/',
            'THB': '฿',
            'SGD': 'S$',
            'MYR': 'RM',
            'IDR': 'Rp',
            'PHP': '₱',
            'VND': '₫',
            'KRW': '₩',
            'TWD': 'NT$',
            'HKD': 'HK$',
            'NZD': 'NZ$',
            'ILS': '₪',
            'SAR': '﷼',
            'AED': 'د.إ',
            'EGP': '£',
            'MAD': 'د.م.',
            'TND': 'د.ت',
            'DZD': 'د.ج',
            'LBP': 'ل.ل',
            'JOD': 'د.ا',
            'KWD': 'د.ك',
            'QAR': 'ر.ق',
            'OMR': 'ر.ع.',
            'BHD': 'د.ب',
        }
        
        # Locale mappings for common currencies
        self.currency_locales = {
            'USD': 'en_US',
            'EUR': 'de_DE',
            'GBP': 'en_GB',
            'JPY': 'ja_JP',
            'CNY': 'zh_CN',
            'INR': 'hi_IN',
            'BRL': 'pt_BR',
            'CAD': 'en_CA',
            'AUD': 'en_AU',
            'CHF': 'de_CH',
            'SEK': 'sv_SE',
            'NOK': 'nb_NO',
            'DKK': 'da_DK',
            'PLN': 'pl_PL',
            'CZK': 'cs_CZ',
            'HUF': 'hu_HU',
            'RUB': 'ru_RU',
            'TRY': 'tr_TR',
            'ZAR': 'en_ZA',
            'MXN': 'es_MX',
            'ARS': 'es_AR',
            'CLP': 'es_CL',
            'COP': 'es_CO',
            'PEN': 'es_PE',
            'THB': 'th_TH',
            'SGD': 'en_SG',
            'MYR': 'ms_MY',
            'IDR': 'id_ID',
            'PHP': 'fil_PH',
            'VND': 'vi_VN',
            'KRW': 'ko_KR',
            'TWD': 'zh_TW',
            'HKD': 'zh_HK',
            'NZD': 'en_NZ',
            'ILS': 'he_IL',
            'SAR': 'ar_SA',
            'AED': 'ar_AE',
            'EGP': 'ar_EG',
        }
    
    def get_locale(self, locale_str: str) -> Locale:
        """Get Babel Locale object with caching"""
        if locale_str not in self.locale_cache:
            try:
                self.locale_cache[locale_str] = Locale.parse(locale_str)
            except Exception as e:
                logger.warning(f"Failed to parse locale {locale_str}: {e}")
                # Fallback to English
                self.locale_cache[locale_str] = Locale.parse('en_US')
        
        return self.locale_cache[locale_str]
    
    def format_currency_amount(self, amount: Decimal, currency: str, locale: str = None) -> str:
        """Format currency amount according to locale"""
        try:
            # Determine locale
            if not locale:
                locale = self.currency_locales.get(currency, 'en_US')
            
            locale_obj = self.get_locale(locale)
            
            # Format using Babel
            formatted = format_currency(amount, currency, locale=locale_obj)
            return formatted
            
        except Exception as e:
            logger.warning(f"Failed to format currency {amount} {currency} for locale {locale}: {e}")
            # Fallback formatting
            return self._fallback_currency_format(amount, currency)
    
    def _fallback_currency_format(self, amount: Decimal, currency: str) -> str:
        """Fallback currency formatting when Babel fails"""
        symbol = self.currency_symbols.get(currency, currency)
        
        # Basic formatting based on currency
        if currency in ['JPY', 'KRW', 'VND', 'IDR']:
            # No decimal places for these currencies
            return f"{symbol}{amount:,.0f}"
        elif currency in ['BHD', 'JOD', 'KWD', 'OMR']:
            # Three decimal places for these currencies
            return f"{symbol}{amount:,.3f}"
        else:
            # Two decimal places for most currencies
            return f"{symbol}{amount:,.2f}"
    
    def format_number(self, number: Decimal, locale: str = 'en_US') -> str:
        """Format number according to locale"""
        try:
            locale_obj = self.get_locale(locale)
            return format_decimal(number, locale=locale_obj)
        except Exception as e:
            logger.warning(f"Failed to format number {number} for locale {locale}: {e}")
            return f"{number:,.2f}"
    
    def number_to_words(self, amount: Decimal, currency: str, locale: str = 'en_US') -> str:
        """Convert number to words in specified language"""
        try:
            # Extract language from locale
            lang = locale.split('_')[0]
            
            # Handle special cases for num2words
            lang_mapping = {
                'en': 'en',
                'es': 'es',
                'fr': 'fr',
                'de': 'de',
                'it': 'it',
                'pt': 'pt',
                'ru': 'ru',
                'pl': 'pl',
                'nl': 'nl',
                'tr': 'tr',
                'ar': 'ar',
                'he': 'he',
                'hi': 'en',  # Fallback to English for Hindi
                'zh': 'en',  # Fallback to English for Chinese
                'ja': 'en',  # Fallback to English for Japanese
                'ko': 'en',  # Fallback to English for Korean
                'th': 'en',  # Fallback to English for Thai
                'vi': 'en',  # Fallback to English for Vietnamese
            }
            
            target_lang = lang_mapping.get(lang, 'en')
            
            # Split amount into integer and decimal parts
            integer_part = int(amount)
            decimal_part = int((amount - integer_part) * 100)
            
            # Convert to words
            if target_lang == 'ar':
                # Special handling for Arabic
                words = num2words(integer_part, lang='ar')
                if decimal_part > 0:
                    decimal_words = num2words(decimal_part, lang='ar')
                    words += f" و {decimal_words} قرش"
            else:
                words = num2words(integer_part, lang=target_lang)
                if decimal_part > 0:
                    decimal_words = num2words(decimal_part, lang=target_lang)
                    if target_lang == 'en':
                        words += f" and {decimal_words} cents"
                    elif target_lang == 'es':
                        words += f" con {decimal_words} centavos"
                    elif target_lang == 'fr':
                        words += f" et {decimal_words} centimes"
                    elif target_lang == 'de':
                        words += f" und {decimal_words} Cent"
                    elif target_lang == 'it':
                        words += f" e {decimal_words} centesimi"
                    elif target_lang == 'pt':
                        words += f" e {decimal_words} centavos"
                    else:
                        words += f" {decimal_words}"
            
            # Add currency name
            currency_names = {
                'USD': {'en': 'dollars', 'es': 'dólares', 'fr': 'dollars', 'de': 'Dollar'},
                'EUR': {'en': 'euros', 'es': 'euros', 'fr': 'euros', 'de': 'Euro'},
                'GBP': {'en': 'pounds', 'es': 'libras', 'fr': 'livres', 'de': 'Pfund'},
                'JPY': {'en': 'yen', 'es': 'yenes', 'fr': 'yens', 'de': 'Yen'},
            }
            
            currency_name = currency_names.get(currency, {}).get(target_lang, currency.lower())
            
            return f"{words} {currency_name}".strip()
            
        except Exception as e:
            logger.warning(f"Failed to convert {amount} to words in {locale}: {e}")
            return f"{amount} {currency}"
    
    def format_date_locale(self, date_obj: date, locale: str = 'en_US', format_type: str = 'medium') -> str:
        """Format date according to locale"""
        try:
            locale_obj = self.get_locale(locale)
            return format_date(date_obj, format=format_type, locale=locale_obj)
        except Exception as e:
            logger.warning(f"Failed to format date {date_obj} for locale {locale}: {e}")
            return date_obj.strftime('%Y-%m-%d')
    
    def format_datetime_locale(self, datetime_obj: datetime, locale: str = 'en_US', format_type: str = 'medium') -> str:
        """Format datetime according to locale"""
        try:
            locale_obj = self.get_locale(locale)
            return format_datetime(datetime_obj, format=format_type, locale=locale_obj)
        except Exception as e:
            logger.warning(f"Failed to format datetime {datetime_obj} for locale {locale}: {e}")
            return datetime_obj.strftime('%Y-%m-%d %H:%M:%S')
    
    def get_currency_info(self, currency: str) -> Dict[str, any]:
        """Get currency information"""
        return {
            'code': currency,
            'symbol': self.currency_symbols.get(currency, currency),
            'default_locale': self.currency_locales.get(currency, 'en_US'),
            'decimal_places': self._get_decimal_places(currency)
        }
    
    def _get_decimal_places(self, currency: str) -> int:
        """Get number of decimal places for currency"""
        if currency in ['JPY', 'KRW', 'VND', 'IDR', 'CLP', 'PYG', 'UGX', 'RWF']:
            return 0
        elif currency in ['BHD', 'JOD', 'KWD', 'OMR', 'TND']:
            return 3
        else:
            return 2
    
    def detect_locale_from_currency(self, currency: str) -> str:
        """Detect appropriate locale from currency"""
        return self.currency_locales.get(currency, 'en_US')
    
    def get_supported_currencies(self) -> list:
        """Get list of supported currencies"""
        return list(self.currency_symbols.keys())
    
    def get_supported_locales(self) -> list:
        """Get list of supported locales"""
        return list(set(self.currency_locales.values()))


class LocaleManager:
    """Manages locale-specific formatting and text direction"""
    
    def __init__(self):
        self.currency_formatter = CurrencyFormatter()
        
        # RTL languages
        self.rtl_languages = {
            'ar', 'he', 'fa', 'ur', 'yi', 'ji', 'iw', 'ku', 'ps', 'sd'
        }
        
        # Language names in their native scripts
        self.language_names = {
            'en': 'English',
            'es': 'Español',
            'fr': 'Français',
            'de': 'Deutsch',
            'it': 'Italiano',
            'pt': 'Português',
            'ru': 'Русский',
            'ar': 'العربية',
            'he': 'עברית',
            'hi': 'हिन्दी',
            'bn': 'বাংলা',
            'th': 'ไทย',
            'zh': '中文',
            'ja': '日本語',
            'ko': '한국어',
            'tr': 'Türkçe',
            'pl': 'Polski',
            'nl': 'Nederlands',
            'sv': 'Svenska',
            'da': 'Dansk',
            'no': 'Norsk',
            'fi': 'Suomi',
            'cs': 'Čeština',
            'sk': 'Slovenčina',
            'hu': 'Magyar',
            'ro': 'Română',
            'bg': 'Български',
            'hr': 'Hrvatski',
            'sr': 'Српски',
            'sl': 'Slovenščina',
            'et': 'Eesti',
            'lv': 'Latviešu',
            'lt': 'Lietuvių',
            'uk': 'Українська',
            'el': 'Ελληνικά',
        }
    
    def is_rtl_locale(self, locale: str) -> bool:
        """Check if locale uses right-to-left text direction"""
        lang = locale.split('_')[0]
        return lang in self.rtl_languages
    
    def get_text_direction(self, locale: str) -> str:
        """Get text direction for locale"""
        return 'rtl' if self.is_rtl_locale(locale) else 'ltr'
    
    def get_language_name(self, locale: str) -> str:
        """Get language name in native script"""
        lang = locale.split('_')[0]
        return self.language_names.get(lang, lang.upper())
    
    def format_address_locale(self, address_parts: Dict[str, str], locale: str) -> str:
        """Format address according to locale conventions"""
        # This is a simplified implementation
        # In a full implementation, you'd have locale-specific address formats
        
        formatted_parts = []
        
        if self.is_rtl_locale(locale):
            # RTL address formatting
            if address_parts.get('country'):
                formatted_parts.append(address_parts['country'])
            if address_parts.get('city'):
                formatted_parts.append(address_parts['city'])
            if address_parts.get('street'):
                formatted_parts.append(address_parts['street'])
        else:
            # LTR address formatting
            if address_parts.get('street'):
                formatted_parts.append(address_parts['street'])
            if address_parts.get('city'):
                formatted_parts.append(address_parts['city'])
            if address_parts.get('country'):
                formatted_parts.append(address_parts['country'])
        
        return ', '.join(formatted_parts)
    
    def get_decimal_separator(self, locale: str) -> str:
        """Get decimal separator for locale"""
        try:
            locale_obj = self.currency_formatter.get_locale(locale)
            return locale_obj.number_symbols.get('decimal', '.')
        except:
            return '.'
    
    def get_thousands_separator(self, locale: str) -> str:
        """Get thousands separator for locale"""
        try:
            locale_obj = self.currency_formatter.get_locale(locale)
            return locale_obj.number_symbols.get('group', ',')
        except:
            return ','


# Global instances
currency_formatter = CurrencyFormatter()
locale_manager = LocaleManager()
