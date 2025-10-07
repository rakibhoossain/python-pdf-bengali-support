#!/usr/bin/env python3
"""
PyMuPDF-based text processor with HarfBuzz complex script shaping
This replaces ReportLab for complex script rendering (Bengali, Arabic, etc.)
"""

import pymupdf
import logging
from typing import Optional, Dict, Any, Tuple
import os

logger = logging.getLogger(__name__)

class PyMuPDFTextProcessor:
    """
    Text processor using PyMuPDF with built-in HarfBuzz text shaping
    Solves Bengali and other complex script rendering issues
    """
    
    def __init__(self):
        """Initialize PyMuPDF text processor"""
        self.default_css = """
        body {
            font-family: 'Noto Sans', sans-serif;
            margin: 2px;
            line-height: 1.4;
        }
        
        h1, h2, h3 {
            margin: 0 0 8px 0;
            line-height: 1.2;
        }
        
        p {
            margin: 0 0 6px 0;
        }
        
        .bengali {
            font-family: 'Noto Sans Bengali', 'Noto Sans', sans-serif;
        }
        
        .arabic {
            font-family: 'Noto Sans Arabic', 'Noto Sans', sans-serif;
            direction: rtl;
        }
        
        .thai {
            font-family: 'Noto Sans Thai', 'Noto Sans', sans-serif;
        }
        
        .korean {
            font-family: 'Noto Sans KR', 'Noto Sans', sans-serif;
        }
        
        .japanese {
            font-family: 'Noto Sans JP', 'Noto Sans', sans-serif;
        }
        
        .chinese {
            font-family: 'Noto Sans SC', 'Noto Sans', sans-serif;
        }
        """
    
    def detect_script_class(self, text: str) -> str:
        """
        Detect the primary script in text and return appropriate CSS class
        """
        if not text:
            return ""
        
        # Count characters by script
        script_counts = {
            'bengali': 0,
            'arabic': 0,
            'thai': 0,
            'korean': 0,
            'japanese': 0,
            'chinese': 0,
        }
        
        for char in text:
            code = ord(char)
            
            # Bengali script (U+0980-U+09FF)
            if 0x0980 <= code <= 0x09FF:
                script_counts['bengali'] += 1
            # Arabic script (U+0600-U+06FF, U+0750-U+077F, U+08A0-U+08FF)
            elif (0x0600 <= code <= 0x06FF) or (0x0750 <= code <= 0x077F) or (0x08A0 <= code <= 0x08FF):
                script_counts['arabic'] += 1
            # Thai script (U+0E00-U+0E7F)
            elif 0x0E00 <= code <= 0x0E7F:
                script_counts['thai'] += 1
            # Korean Hangul (U+AC00-U+D7AF, U+1100-U+11FF, U+3130-U+318F)
            elif (0xAC00 <= code <= 0xD7AF) or (0x1100 <= code <= 0x11FF) or (0x3130 <= code <= 0x318F):
                script_counts['korean'] += 1
            # Japanese Hiragana/Katakana (U+3040-U+309F, U+30A0-U+30FF)
            elif (0x3040 <= code <= 0x309F) or (0x30A0 <= code <= 0x30FF):
                script_counts['japanese'] += 1
            # CJK Ideographs (U+4E00-U+9FFF) - could be Chinese or Japanese
            elif 0x4E00 <= code <= 0x9FFF:
                script_counts['chinese'] += 1
        
        # Return the script with the highest count
        if script_counts['bengali'] > 0:
            return 'bengali'
        elif script_counts['arabic'] > 0:
            return 'arabic'
        elif script_counts['thai'] > 0:
            return 'thai'
        elif script_counts['korean'] > 0:
            return 'korean'
        elif script_counts['japanese'] > 0:
            return 'japanese'
        elif script_counts['chinese'] > 0:
            return 'chinese'
        
        return ""
    
    def create_html_text(self, text: str, style: str = "normal", font_size: int = 12) -> str:
        """
        Create HTML text with appropriate script-specific styling
        """
        if not text:
            return ""
        
        # Detect script and apply appropriate class
        script_class = self.detect_script_class(text)
        class_attr = f' class="{script_class}"' if script_class else ""
        
        # Apply styling based on style parameter
        if style.lower() in ['title', 'heading1', 'h1']:
            return f'<h1{class_attr} style="font-size: {font_size + 6}px;">{text}</h1>'
        elif style.lower() in ['heading2', 'h2']:
            return f'<h2{class_attr} style="font-size: {font_size + 4}px;">{text}</h2>'
        elif style.lower() in ['heading3', 'h3']:
            return f'<h3{class_attr} style="font-size: {font_size + 2}px;">{text}</h3>'
        elif style.lower() in ['bold', 'strong']:
            return f'<p{class_attr} style="font-size: {font_size}px; font-weight: bold;">{text}</p>'
        elif style.lower() in ['italic', 'emphasis']:
            return f'<p{class_attr} style="font-size: {font_size}px; font-style: italic;">{text}</p>'
        else:
            return f'<p{class_attr} style="font-size: {font_size}px;">{text}</p>'
    
    def render_text_to_page(self, page: pymupdf.Page, rect: Tuple[float, float, float, float], 
                           text: str, style: str = "normal", font_size: int = 12) -> Tuple[float, float]:
        """
        Render text to a PyMuPDF page using HarfBuzz text shaping
        
        Args:
            page: PyMuPDF page object
            rect: Rectangle (x1, y1, x2, y2) for text placement
            text: Text to render
            style: Text style (normal, bold, italic, heading1, etc.)
            font_size: Font size in points
            
        Returns:
            Tuple of (spare_height, scale_factor)
        """
        try:
            # Create HTML content with proper styling
            html_content = self.create_html_text(text, style, font_size)
            
            # Use PyMuPDF's insert_htmlbox with HarfBuzz text shaping
            result = page.insert_htmlbox(
                rect,
                html_content,
                css=self.default_css
            )
            
            logger.debug(f"Rendered text with PyMuPDF: {text[:50]}...")
            return result
            
        except Exception as e:
            logger.error(f"Failed to render text with PyMuPDF: {e}")
            return (-1.0, 1.0)
    
    def create_document(self, page_size: Tuple[float, float] = (595, 842)) -> pymupdf.Document:
        """
        Create a new PyMuPDF document
        
        Args:
            page_size: Page size as (width, height) in points
            
        Returns:
            PyMuPDF Document object
        """
        doc = pymupdf.open()  # Create new document
        return doc
    
    def add_page(self, doc: pymupdf.Document, page_size: Tuple[float, float] = (595, 842)) -> pymupdf.Page:
        """
        Add a new page to the document
        
        Args:
            doc: PyMuPDF document
            page_size: Page size as (width, height) in points
            
        Returns:
            PyMuPDF Page object
        """
        page = doc.new_page(width=page_size[0], height=page_size[1])
        return page
    
    def save_document(self, doc: pymupdf.Document, filename: str) -> None:
        """
        Save the document to file
        
        Args:
            doc: PyMuPDF document
            filename: Output filename
        """
        try:
            # Optimize the document
            doc.subset_fonts()  # Create font subsets to reduce file size
            doc.save(filename, garbage=3, deflate=True)
            logger.info(f"Saved PyMuPDF document: {filename}")
            
        except Exception as e:
            logger.error(f"Failed to save PyMuPDF document: {e}")
            raise
        finally:
            doc.close()

# Global instance
pymupdf_processor = PyMuPDFTextProcessor()
