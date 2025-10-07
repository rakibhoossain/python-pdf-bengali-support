"""
Arabic text reshaper based on Odoo's implementation
Simplified version of arabic-reshaper for RTL text support
"""

import re
import unicodedata
from itertools import repeat
from typing import Dict, List, Tuple

# Arabic letter forms
UNSHAPED = 0
ISOLATED = 1
INITIAL = 2
MEDIAL = 3
FINAL = 4

# Special characters
TATWEEL = '\u0640'
ZWJ = '\u200D'  # Zero Width Joiner

# Harakat (diacritics) regex
HARAKAT_RE = re.compile(
    '['
    '\u0610-\u061a'
    '\u064b-\u065f'
    '\u0670'
    '\u06d6-\u06dc'
    '\u06df-\u06e8'
    '\u06ea-\u06ed'
    '\u08d4-\u08e1'
    '\u08d4-\u08ed'
    '\u08e3-\u08ff'
    ']',
    re.UNICODE | re.VERBOSE
)

# Common Arabic ligatures
LIGATURES_RE = re.compile("""
    \u0627\u0644\u0644\u0647 # ARABIC LIGATURE ALLAH
  | \u0644\u0627 # ARABIC LIGATURE LAM WITH ALEF
  | \u0644\u0623 # ARABIC LIGATURE LAM WITH ALEF WITH HAMZA ABOVE
  | \u0644\u0625 # ARABIC LIGATURE LAM WITH ALEF WITH HAMZA BELOW
  | \u0644\u0622 # ARABIC LIGATURE LAM WITH ALEF WITH MADDA ABOVE
""", re.UNICODE | re.VERBOSE)

# Load Arabic letters from external file for better maintainability
def _load_arabic_letters():
    """Load Arabic letters with their contextual forms"""
    return {
        # Basic Arabic letters with their contextual forms [UNSHAPED, ISOLATED, INITIAL, MEDIAL, FINAL]
        '\u0627': ['\u0627', '\u0627', '\u0627', '\u0627', '\u0627'],  # ALEF
        '\u0628': ['\u0628', '\uFE8F', '\uFE91', '\uFE92', '\uFE90'],  # BEH
        '\u062A': ['\u062A', '\uFE95', '\uFE97', '\uFE98', '\uFE96'],  # TEH
        '\u062B': ['\u062B', '\uFE99', '\uFE9B', '\uFE9C', '\uFE9A'],  # THEH
        '\u062C': ['\u062C', '\uFE9D', '\uFE9F', '\uFEA0', '\uFE9E'],  # JEEM
        '\u062D': ['\u062D', '\uFEA1', '\uFEA3', '\uFEA4', '\uFEA2'],  # HAH
        '\u062E': ['\u062E', '\uFEA5', '\uFEA7', '\uFEA8', '\uFEA6'],  # KHAH
        '\u062F': ['\u062F', '\uFEA9', '\uFEA9', '\uFEA9', '\uFEAA'],  # DAL
        '\u0630': ['\u0630', '\uFEAB', '\uFEAB', '\uFEAB', '\uFEAC'],  # THAL
        '\u0631': ['\u0631', '\uFEAD', '\uFEAD', '\uFEAD', '\uFEAE'],  # REH
        '\u0632': ['\u0632', '\uFEAF', '\uFEAF', '\uFEAF', '\uFEB0'],  # ZAIN
        '\u0633': ['\u0633', '\uFEB1', '\uFEB3', '\uFEB4', '\uFEB2'],  # SEEN
        '\u0634': ['\u0634', '\uFEB5', '\uFEB7', '\uFEB8', '\uFEB6'],  # SHEEN
        '\u0635': ['\u0635', '\uFEB9', '\uFEBB', '\uFEBC', '\uFEBA'],  # SAD
        '\u0636': ['\u0636', '\uFEBD', '\uFEBF', '\uFEC0', '\uFEBE'],  # DAD
        '\u0637': ['\u0637', '\uFEC1', '\uFEC3', '\uFEC4', '\uFEC2'],  # TAH
        '\u0638': ['\u0638', '\uFEC5', '\uFEC7', '\uFEC8', '\uFEC6'],  # ZAH
        '\u0639': ['\u0639', '\uFEC9', '\uFECB', '\uFECC', '\uFECA'],  # AIN
        '\u063A': ['\u063A', '\uFECD', '\uFECF', '\uFED0', '\uFECE'],  # GHAIN
        '\u0641': ['\u0641', '\uFED1', '\uFED3', '\uFED4', '\uFED2'],  # FEH
        '\u0642': ['\u0642', '\uFED5', '\uFED7', '\uFED8', '\uFED6'],  # QAF
        '\u0643': ['\u0643', '\uFED9', '\uFEDB', '\uFEDC', '\uFEDA'],  # KAF
        '\u0644': ['\u0644', '\uFEDD', '\uFEDF', '\uFEE0', '\uFEDE'],  # LAM
        '\u0645': ['\u0645', '\uFEE1', '\uFEE3', '\uFEE4', '\uFEE2'],  # MEEM
        '\u0646': ['\u0646', '\uFEE5', '\uFEE7', '\uFEE8', '\uFEE6'],  # NOON
        '\u0647': ['\u0647', '\uFEE9', '\uFEEB', '\uFEEC', '\uFEEA'],  # HEH
        '\u0648': ['\u0648', '\uFEED', '\uFEED', '\uFEED', '\uFEEE'],  # WAW
        '\u064A': ['\u064A', '\uFEF1', '\uFEF3', '\uFEF4', '\uFEF2'],  # YEH
    }

LETTERS_ARABIC = _load_arabic_letters()


def connects_with_letter_before(letter: str, letters_dict: Dict) -> bool:
    """Check if letter can connect with the letter before it"""
    if letter not in letters_dict:
        return False
    # Can connect if it has FINAL or MEDIAL forms
    forms = letters_dict[letter]
    return forms[FINAL] != forms[ISOLATED] or forms[MEDIAL] != forms[ISOLATED]


def connects_with_letter_after(letter: str, letters_dict: Dict) -> bool:
    """Check if letter can connect with the letter after it"""
    if letter not in letters_dict:
        return False
    # Can connect if it has INITIAL or MEDIAL forms
    forms = letters_dict[letter]
    return forms[INITIAL] != forms[ISOLATED] or forms[MEDIAL] != forms[ISOLATED]


def connects_with_letters_before_and_after(letter: str, letters_dict: Dict) -> bool:
    """Check if letter can connect with letters before and after it"""
    if letter not in letters_dict:
        return False
    # Can connect if it has MEDIAL form
    forms = letters_dict[letter]
    return forms[MEDIAL] != forms[ISOLATED]


def reshape_arabic(text: str) -> str:
    """
    Reshape Arabic text for proper display
    Based on Odoo's simplified arabic-reshaper implementation
    """
    if not text:
        return ''

    output = []
    LETTER = 0
    FORM = 1
    NOT_SUPPORTED = -1

    # Process each character
    for letter in text:
        if HARAKAT_RE.match(letter):
            # Skip harakat (diacritics) for now
            continue
        elif letter not in LETTERS_ARABIC:
            output.append((letter, NOT_SUPPORTED))
        elif not output:  # first letter
            output.append((letter, ISOLATED))
        else:
            previous_letter = output[-1]
            if (
                previous_letter[FORM] == NOT_SUPPORTED or
                not connects_with_letter_before(letter, LETTERS_ARABIC) or
                not connects_with_letter_after(previous_letter[LETTER], LETTERS_ARABIC) or
                (previous_letter[FORM] == FINAL and not connects_with_letters_before_and_after(previous_letter[LETTER], LETTERS_ARABIC))
            ):
                output.append((letter, ISOLATED))
            elif previous_letter[FORM] == ISOLATED:
                output[-1] = (previous_letter[LETTER], INITIAL)
                output.append((letter, FINAL))
            else:
                output[-1] = (previous_letter[LETTER], MEDIAL)
                output.append((letter, FINAL))

        # Remove ZWJ if it's the second to last item
        if len(output) > 1 and output[-2][LETTER] == ZWJ:
            output.pop(len(output) - 2)

    if output and output[-1][LETTER] == ZWJ:
        output.pop()

    # Build result
    result = []
    for letter, form in output:
        if letter:
            if form == NOT_SUPPORTED or form == UNSHAPED:
                result.append(letter)
            else:
                result.append(LETTERS_ARABIC[letter][form])

    return ''.join(result)


def is_rtl_text(text: str) -> bool:
    """
    Determine if text should be displayed right-to-left
    Based on Odoo's reshape_text function logic
    """
    if not text:
        return False
    
    maybe_rtl_letter = text.lstrip()[:1] or ' '
    maybe_ltr_text = text[1:]
    first_letter_is_rtl = unicodedata.bidirectional(maybe_rtl_letter) in ('AL', 'R')
    no_letter_is_ltr = not any(unicodedata.bidirectional(letter) == 'L' for letter in maybe_ltr_text)
    
    return first_letter_is_rtl and no_letter_is_ltr


def reshape_text(text: str) -> str:
    """
    Reshape text for proper display, handling RTL languages
    Based on Odoo's reshape_text function
    """
    if not text:
        return ''
    
    if is_rtl_text(text):
        # Reshape Arabic text and reverse for RTL display
        reshaped = reshape_arabic(text)
        return reshaped[::-1]
    
    return text
