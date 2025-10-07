"""
Image processing utilities for PDF generation
Handles image optimization, background templates, and watermarks
"""

import io
import base64
import logging
import requests
from typing import Optional, Tuple, Union
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from reportlab.lib.utils import ImageReader
from reportlab.platypus import Flowable
from reportlab.lib.units import mm, inch

from src.core.config import settings

logger = logging.getLogger(__name__)


class ImageProcessor:
    """Handles image processing for PDF generation"""
    
    def __init__(self):
        self.max_image_size = settings.MAX_IMAGE_SIZE
        self.compression_quality = settings.IMAGE_COMPRESSION_QUALITY
        self.cache = {}
    
    def load_image(self, image_source: str) -> Optional[Image.Image]:
        """
        Load image from various sources (URL, base64, file path)
        
        Args:
            image_source: URL, base64 string, or file path
            
        Returns:
            PIL Image object or None if failed
        """
        try:
            # Check cache first
            if image_source in self.cache:
                return self.cache[image_source].copy()
            
            image = None
            
            if image_source.startswith('data:image/'):
                # Base64 encoded image
                image = self._load_base64_image(image_source)
            elif image_source.startswith(('http://', 'https://')):
                # URL image
                image = self._load_url_image(image_source)
            else:
                # File path
                image = self._load_file_image(image_source)
            
            if image:
                # Validate image size
                if self._get_image_size_bytes(image) > self.max_image_size:
                    logger.warning(f"Image too large: {self._get_image_size_bytes(image)} bytes")
                    image = self._resize_image_to_limit(image)
                
                # Cache the image
                self.cache[image_source] = image.copy()
                
                return image
            
        except Exception as e:
            logger.error(f"Failed to load image from {image_source}: {e}")
        
        return None
    
    def _load_base64_image(self, base64_string: str) -> Optional[Image.Image]:
        """Load image from base64 string"""
        try:
            # Extract base64 data
            if ',' in base64_string:
                base64_data = base64_string.split(',')[1]
            else:
                base64_data = base64_string
            
            # Decode and load
            image_data = base64.b64decode(base64_data)
            image = Image.open(io.BytesIO(image_data))
            
            # Convert to RGB if necessary
            if image.mode in ('RGBA', 'LA', 'P'):
                image = image.convert('RGB')
            
            return image
            
        except Exception as e:
            logger.error(f"Failed to load base64 image: {e}")
            return None
    
    def _load_url_image(self, url: str) -> Optional[Image.Image]:
        """Load image from URL (supports AWS S3, DigitalOcean Spaces, etc.)"""
        try:
            # Add headers for better compatibility with cloud storage
            headers = {
                'User-Agent': 'PDF-Generator-Service/1.0',
                'Accept': 'image/*',
            }

            logger.info(f"Loading image from URL: {url}")
            response = requests.get(url, timeout=30, stream=True, headers=headers)
            response.raise_for_status()

            # Check content type
            content_type = response.headers.get('content-type', '')
            logger.debug(f"Image content type: {content_type}")

            if not content_type.startswith('image/'):
                # Some cloud storage services might not set proper content-type
                # Try to load anyway if URL suggests it's an image
                if not any(ext in url.lower() for ext in ['.jpg', '.jpeg', '.png', '.gif', '.bmp', '.webp']):
                    logger.warning(f"URL does not appear to be an image: {content_type}")
                    return None

            # Check content length
            content_length = response.headers.get('content-length')
            if content_length and int(content_length) > self.max_image_size:
                logger.warning(f"Image too large: {content_length} bytes (max: {self.max_image_size})")
                return None

            # Load image
            image_data = response.content
            logger.debug(f"Downloaded image: {len(image_data)} bytes")

            image = Image.open(io.BytesIO(image_data))

            # Convert to RGB if necessary
            if image.mode in ('RGBA', 'LA', 'P'):
                image = image.convert('RGB')

            logger.info(f"Successfully loaded image: {image.size[0]}x{image.size[1]} pixels")
            return image

        except requests.exceptions.Timeout:
            logger.error(f"Timeout loading image from URL: {url}")
            return None
        except requests.exceptions.RequestException as e:
            logger.error(f"Request failed for image URL {url}: {e}")
            return None
        except Exception as e:
            logger.error(f"Failed to load image from URL {url}: {e}")
            return None
    
    def _load_file_image(self, file_path: str) -> Optional[Image.Image]:
        """Load image from file path"""
        try:
            path = Path(file_path)
            
            # Check if file exists
            if not path.exists():
                # Try relative to assets path
                assets_path = Path(settings.ASSETS_PATH) / file_path
                if assets_path.exists():
                    path = assets_path
                else:
                    logger.warning(f"Image file not found: {file_path}")
                    return None
            
            # Load image
            image = Image.open(path)
            
            # Convert to RGB if necessary
            if image.mode in ('RGBA', 'LA', 'P'):
                image = image.convert('RGB')
            
            return image
            
        except Exception as e:
            logger.error(f"Failed to load image from file {file_path}: {e}")
            return None
    
    def optimize_image(self, image: Image.Image, max_width: int = 1200, max_height: int = 1200) -> Image.Image:
        """
        Optimize image for PDF inclusion
        
        Args:
            image: PIL Image object
            max_width: Maximum width in pixels
            max_height: Maximum height in pixels
            
        Returns:
            Optimized PIL Image object
        """
        try:
            # Calculate new size maintaining aspect ratio
            width, height = image.size
            
            if width > max_width or height > max_height:
                # Calculate scaling factor
                scale_w = max_width / width
                scale_h = max_height / height
                scale = min(scale_w, scale_h)
                
                new_width = int(width * scale)
                new_height = int(height * scale)
                
                # Resize with high-quality resampling
                image = image.resize((new_width, new_height), Image.Resampling.LANCZOS)
            
            # Optimize for file size
            if image.mode != 'RGB':
                image = image.convert('RGB')
            
            return image
            
        except Exception as e:
            logger.error(f"Failed to optimize image: {e}")
            return image
    
    def create_watermark(self, text: str, image_size: Tuple[int, int], opacity: float = 0.3) -> Image.Image:
        """
        Create a watermark image
        
        Args:
            text: Watermark text
            image_size: Size of the target image (width, height)
            opacity: Watermark opacity (0.0 to 1.0)
            
        Returns:
            PIL Image object with watermark
        """
        try:
            width, height = image_size
            
            # Create transparent image
            watermark = Image.new('RGBA', (width, height), (255, 255, 255, 0))
            draw = ImageDraw.Draw(watermark)
            
            # Try to load a font
            try:
                # Try to find a suitable font
                font_size = min(width, height) // 10
                font = ImageFont.truetype("arial.ttf", font_size)
            except:
                try:
                    font = ImageFont.load_default()
                except:
                    font = None
            
            if font:
                # Get text size
                bbox = draw.textbbox((0, 0), text, font=font)
                text_width = bbox[2] - bbox[0]
                text_height = bbox[3] - bbox[1]
                
                # Calculate position (center)
                x = (width - text_width) // 2
                y = (height - text_height) // 2
                
                # Calculate alpha value
                alpha = int(255 * opacity)
                
                # Draw text
                draw.text((x, y), text, font=font, fill=(128, 128, 128, alpha))
            
            return watermark
            
        except Exception as e:
            logger.error(f"Failed to create watermark: {e}")
            # Return empty transparent image
            return Image.new('RGBA', image_size, (255, 255, 255, 0))
    
    def apply_watermark(self, image: Image.Image, watermark_text: str, opacity: float = 0.3) -> Image.Image:
        """
        Apply watermark to an image
        
        Args:
            image: Base image
            watermark_text: Text for watermark
            opacity: Watermark opacity
            
        Returns:
            Image with watermark applied
        """
        try:
            # Create watermark
            watermark = self.create_watermark(watermark_text, image.size, opacity)
            
            # Convert base image to RGBA if needed
            if image.mode != 'RGBA':
                image = image.convert('RGBA')
            
            # Composite images
            watermarked = Image.alpha_composite(image, watermark)
            
            # Convert back to RGB
            if watermarked.mode == 'RGBA':
                # Create white background
                background = Image.new('RGB', watermarked.size, (255, 255, 255))
                background.paste(watermarked, mask=watermarked.split()[-1])
                watermarked = background
            
            return watermarked
            
        except Exception as e:
            logger.error(f"Failed to apply watermark: {e}")
            return image
    
    def create_background_template(self, width: int, height: int, background_image: Optional[str] = None, opacity: float = 0.1) -> Image.Image:
        """
        Create a background template for PDF pages

        Args:
            width: Template width in pixels
            height: Template height in pixels
            background_image: Optional background image source (supports AWS S3, DigitalOcean Spaces URLs)
            opacity: Background opacity (0.0 to 1.0, default 0.1 for subtle background)

        Returns:
            PIL Image object for background
        """
        try:
            if background_image:
                logger.info(f"Creating background template from: {background_image}")

                # Load and process background image (supports remote URLs)
                bg_image = self.load_image(background_image)
                if bg_image:
                    logger.debug(f"Original background image size: {bg_image.size}")

                    # Optimize background image for PDF use
                    bg_image = self.optimize_image(bg_image, max_width=width*2, max_height=height*2)

                    # Resize to fit template while maintaining aspect ratio
                    bg_ratio = bg_image.size[0] / bg_image.size[1]
                    template_ratio = width / height

                    if bg_ratio > template_ratio:
                        # Background is wider, fit to height
                        new_height = height
                        new_width = int(height * bg_ratio)
                    else:
                        # Background is taller, fit to width
                        new_width = width
                        new_height = int(width / bg_ratio)

                    bg_image = bg_image.resize((new_width, new_height), Image.Resampling.LANCZOS)

                    # Center crop if needed
                    if new_width > width or new_height > height:
                        left = (new_width - width) // 2
                        top = (new_height - height) // 2
                        bg_image = bg_image.crop((left, top, left + width, top + height))

                    # Create background with specified opacity
                    if bg_image.mode != 'RGBA':
                        bg_image = bg_image.convert('RGBA')

                    # Apply opacity
                    alpha = bg_image.split()[-1]
                    alpha = alpha.point(lambda p: int(p * opacity))
                    bg_image.putalpha(alpha)

                    # Composite with white background
                    background = Image.new('RGB', (width, height), (255, 255, 255))
                    if bg_image.size == (width, height):
                        background.paste(bg_image, (0, 0), bg_image)
                    else:
                        # Center the background image
                        x = (width - bg_image.size[0]) // 2
                        y = (height - bg_image.size[1]) // 2
                        background.paste(bg_image, (x, y), bg_image)

                    logger.info(f"Background template created successfully: {width}x{height}")
                    return background
                else:
                    logger.warning(f"Failed to load background image from: {background_image}")

            # Create simple white background
            logger.debug(f"Creating plain white background: {width}x{height}")
            return Image.new('RGB', (width, height), (255, 255, 255))

        except Exception as e:
            logger.error(f"Failed to create background template: {e}")
            return Image.new('RGB', (width, height), (255, 255, 255))
    
    def _get_image_size_bytes(self, image: Image.Image) -> int:
        """Get image size in bytes"""
        try:
            buffer = io.BytesIO()
            image.save(buffer, format='JPEG', quality=self.compression_quality)
            return len(buffer.getvalue())
        except:
            # Rough estimation
            return image.size[0] * image.size[1] * 3
    
    def _resize_image_to_limit(self, image: Image.Image) -> Image.Image:
        """Resize image to fit within size limit"""
        try:
            # Start with current size
            width, height = image.size
            
            # Reduce size until under limit
            while self._get_image_size_bytes(image) > self.max_image_size:
                width = int(width * 0.9)
                height = int(height * 0.9)
                image = image.resize((width, height), Image.Resampling.LANCZOS)
                
                # Prevent infinite loop
                if width < 100 or height < 100:
                    break
            
            return image
            
        except Exception as e:
            logger.error(f"Failed to resize image: {e}")
            return image
    
    def to_reportlab_image(self, image: Image.Image) -> ImageReader:
        """Convert PIL Image to ReportLab ImageReader"""
        try:
            # Save to buffer
            buffer = io.BytesIO()
            image.save(buffer, format='JPEG', quality=self.compression_quality)
            buffer.seek(0)
            
            return ImageReader(buffer)
            
        except Exception as e:
            logger.error(f"Failed to convert image to ReportLab format: {e}")
            return None


class BackgroundFlowable(Flowable):
    """Custom flowable for adding background images to PDF pages (supports AWS S3, DigitalOcean Spaces)"""

    def __init__(self, image_processor: ImageProcessor, background_source: str, page_width: float, page_height: float, opacity: float = 0.1):
        Flowable.__init__(self)
        self.image_processor = image_processor
        self.background_source = background_source
        self.page_width = page_width
        self.page_height = page_height
        self.opacity = opacity
        # Set to zero size so it doesn't take up space in the layout
        self.width = 0
        self.height = 0

    def draw(self):
        """Draw the background image from remote URL"""
        try:
            logger.debug(f"Drawing background from: {self.background_source}")

            # Save canvas state
            self.canv.saveState()

            # Convert page dimensions to pixels (assuming 72 DPI)
            width_px = int(self.page_width * 72 / 72)  # Already in points
            height_px = int(self.page_height * 72 / 72)

            # Create background template with remote image
            bg_template = self.image_processor.create_background_template(
                width_px, height_px, self.background_source, self.opacity
            )

            if bg_template:
                # Convert to ReportLab format
                rl_image = self.image_processor.to_reportlab_image(bg_template)
                if rl_image:
                    # Draw at absolute position (0,0) with full page size
                    # This draws behind all other content
                    self.canv.drawImage(rl_image, 0, 0, self.page_width, self.page_height)
                    logger.debug("Background image drawn successfully")
                else:
                    logger.warning("Failed to convert background to ReportLab format")
            else:
                logger.warning("Failed to create background template")

            # Restore canvas state
            self.canv.restoreState()

        except Exception as e:
            logger.error(f"Failed to draw background image from {self.background_source}: {e}")
            # Don't raise exception - continue without background


class WatermarkFlowable(Flowable):
    """Custom flowable for adding watermarks to PDF pages"""
    
    def __init__(self, text: str, page_width: float, page_height: float, opacity: float = 0.3):
        Flowable.__init__(self)
        self.text = text
        self.page_width = page_width
        self.page_height = page_height
        self.opacity = opacity
        # Set to zero size so it doesn't take up space in the layout
        self.width = 0
        self.height = 0
    
    def draw(self):
        """Draw the watermark"""
        try:
            from reportlab.lib import colors
            
            # Save graphics state
            self.canv.saveState()
            
            # Set transparency
            self.canv.setFillColorRGB(0.7, 0.7, 0.7, alpha=self.opacity)
            
            # Set font
            self.canv.setFont("Helvetica-Bold", 48)
            
            # Calculate position (center, rotated)
            x = self.page_width / 2
            y = self.page_height / 2
            
            # Rotate and draw text
            self.canv.translate(x, y)
            self.canv.rotate(45)
            
            # Center the text
            text_width = self.canv.stringWidth(self.text, "Helvetica-Bold", 48)
            self.canv.drawString(-text_width / 2, 0, self.text)
            
            # Restore graphics state
            self.canv.restoreState()
            
        except Exception as e:
            logger.error(f"Failed to draw watermark: {e}")


# Global image processor instance
image_processor = ImageProcessor()
