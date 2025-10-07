# Background Templates - Remote URL Support

The PDF Generation Microservice supports remote background templates from cloud storage services like AWS S3, DigitalOcean Spaces, Google Cloud Storage, and other HTTP/HTTPS accessible image sources.

## Supported Cloud Storage Services

### ✅ DigitalOcean Spaces
```json
{
  "config": {
    "background_template": "https://drm-file.fra1.digitaloceanspaces.com/invoice_watermark/user_id_2455_1665995537.jpg"
  }
}
```

### ✅ AWS S3
```json
{
  "config": {
    "background_template": "https://my-bucket.s3.amazonaws.com/templates/invoice-background.jpg"
  }
}
```

### ✅ Google Cloud Storage
```json
{
  "config": {
    "background_template": "https://storage.googleapis.com/my-bucket/templates/background.png"
  }
}
```

### ✅ Azure Blob Storage
```json
{
  "config": {
    "background_template": "https://mystorageaccount.blob.core.windows.net/container/background.jpg"
  }
}
```

## Features

### 🚀 Automatic Optimization
- **Image Resizing**: Automatically resizes to fit PDF page dimensions
- **Compression**: Optimizes file size while maintaining quality
- **Format Conversion**: Converts to RGB format for PDF compatibility
- **Aspect Ratio**: Maintains original aspect ratio with smart cropping

### 🎨 Visual Enhancement
- **Opacity Control**: Default 10% opacity for subtle backgrounds
- **Centering**: Automatically centers background images
- **Fallback**: Graceful fallback to plain white background if URL fails

### ⚡ Performance
- **Timeout Protection**: 30-second timeout for remote image loading
- **Caching**: Efficient image processing and caching
- **Error Handling**: Continues PDF generation even if background fails

## Configuration Options

### Basic Configuration
```json
{
  "config": {
    "background_template": "https://your-cdn.com/background.jpg",
    "page_size": "A4",
    "watermark": "CONFIDENTIAL"
  }
}
```

### Advanced Configuration
The background template system automatically handles:
- **Image Format Detection**: Supports JPG, PNG, GIF, BMP, WebP
- **Size Optimization**: Prevents oversized PDFs
- **Network Resilience**: Handles network timeouts and errors
- **Content-Type Validation**: Validates image content types

## Implementation Details

### Image Loading Process
1. **URL Validation**: Validates the provided URL format
2. **HTTP Request**: Makes secure HTTPS request with proper headers
3. **Content Validation**: Checks content type and file size
4. **Image Processing**: Loads and optimizes the image
5. **PDF Integration**: Converts to ReportLab-compatible format

### Error Handling
- **Network Errors**: Timeout, connection refused, DNS errors
- **HTTP Errors**: 404, 403, 500 status codes
- **Image Errors**: Invalid format, corrupted files
- **Size Limits**: Images exceeding 10MB are rejected

### Security Considerations
- **HTTPS Only**: Recommends HTTPS URLs for security
- **Content Validation**: Validates image content types
- **Size Limits**: Prevents memory exhaustion attacks
- **Timeout Protection**: Prevents hanging requests

## Testing

### Unit Tests
```bash
# Test remote background functionality
pytest tests/test_remote_background.py -v

# Test specific AWS URL
pytest tests/test_remote_background.py::TestRemoteBackgroundTemplate::test_aws_background_template_loading -v
```

### Integration Tests
```bash
# Test end-to-end with real AWS URL
pytest tests/test_remote_background.py::TestRemoteBackgroundIntegration::test_end_to_end_aws_background -v
```

### API Testing
```bash
# Test via API with sample request
python examples/test_api.py

# Specific background template test
curl -X POST "http://localhost:8000/api/pdf/generate" \
  -H "Content-Type: application/json" \
  -d '{
    "type": "invoice",
    "document_number": "TEST-001",
    "company": {"name": "Test Co", "address": "123 St"},
    "billing_address": {"name": "Customer", "address": "456 Ave"},
    "products": [{"name": "Item", "sku": "SKU1", "qty": 1, "unit_price": 100, "currency": "USD", "total": 100}],
    "totals": {"subtotal": 100, "tax": 10, "grand_total": 110, "currency": "USD"},
    "config": {
      "background_template": "https://drm-file.fra1.digitaloceanspaces.com/invoice_watermark/user_id_2455_1665995537.jpg"
    }
  }'
```

## Best Practices

### 🎯 Recommended Image Specifications
- **Format**: JPG or PNG
- **Size**: 1200x1600 pixels (A4 ratio) or larger
- **File Size**: Under 5MB for optimal performance
- **Resolution**: 150-300 DPI for print quality

### 🔧 URL Requirements
- **Protocol**: HTTPS preferred for security
- **Accessibility**: Publicly accessible URLs
- **CORS**: Ensure proper CORS headers if needed
- **CDN**: Use CDN for better performance

### 📊 Performance Tips
- **Image Optimization**: Pre-optimize images before uploading
- **CDN Usage**: Use CDN for faster global access
- **Caching**: Implement proper cache headers
- **Monitoring**: Monitor URL availability and response times

## Troubleshooting

### Common Issues

#### Background Not Appearing
1. **Check URL**: Ensure URL is accessible in browser
2. **Check Format**: Verify image format is supported
3. **Check Size**: Ensure image is under 10MB
4. **Check Logs**: Review server logs for error messages

#### Slow PDF Generation
1. **Image Size**: Reduce image file size
2. **Network**: Check network connectivity to image URL
3. **CDN**: Use CDN for faster image delivery
4. **Optimization**: Pre-optimize images

#### Error Messages
- `"Failed to load image from URL"`: URL not accessible
- `"Image too large"`: File size exceeds 10MB limit
- `"Timeout loading image"`: Network timeout (30s limit)
- `"URL does not appear to be an image"`: Invalid content type

### Debug Mode
Enable debug logging to see detailed background processing:
```env
DEBUG=true
```

## Examples

### Real-World Example
```json
{
  "type": "invoice",
  "document_number": "INV-2024-001",
  "company": {
    "name": "Dropmatix Ltd.",
    "address": "123 Global Trade Center, Berlin, Germany"
  },
  "billing_address": {
    "name": "Customer Name",
    "address": "Customer Address"
  },
  "products": [
    {
      "name": "Premium Service",
      "sku": "SERV001",
      "qty": 1,
      "unit_price": 299.99,
      "currency": "USD",
      "total": 299.99
    }
  ],
  "totals": {
    "subtotal": 299.99,
    "tax": 45.00,
    "grand_total": 344.99,
    "currency": "USD"
  },
  "config": {
    "background_template": "https://drm-file.fra1.digitaloceanspaces.com/invoice_watermark/user_id_2455_1665995537.jpg",
    "watermark": "ORIGINAL",
    "page_size": "A4"
  }
}
```

This configuration will generate a professional invoice with the remote background template applied at 10% opacity, creating a subtle branded appearance while maintaining document readability.
