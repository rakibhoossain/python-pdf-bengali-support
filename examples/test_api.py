#!/usr/bin/env python3
"""
Test script for the PDF Generation API
"""

import json
import requests
import sys
from pathlib import Path

def test_pdf_generation():
    """Test PDF generation with sample data"""
    
    # API endpoint
    base_url = "http://localhost:8000"
    
    # Load sample request
    sample_file = Path(__file__).parent / "sample_request.json"
    
    if not sample_file.exists():
        print("Sample request file not found!")
        return False
    
    with open(sample_file, 'r', encoding='utf-8') as f:
        request_data = json.load(f)
    
    print("Testing PDF Generation API...")
    print(f"Document type: {request_data['type']}")
    print(f"Products: {len(request_data['products'])}")
    print(f"Total: {request_data['totals']['grand_total']} {request_data['totals']['currency']}")
    
    try:
        # Test health check
        print("\n1. Testing health check...")
        response = requests.get(f"{base_url}/health")
        if response.status_code == 200:
            print("✓ Health check passed")
        else:
            print(f"✗ Health check failed: {response.status_code}")
            return False
        
        # Test request validation
        print("\n2. Testing request validation...")
        response = requests.post(
            f"{base_url}/api/pdf/validate",
            json=request_data,
            headers={"Content-Type": "application/json"}
        )
        
        if response.status_code == 200:
            print("✓ Request validation passed")
        else:
            print(f"✗ Request validation failed: {response.status_code}")
            print(response.text)
            return False
        
        # Test font listing
        print("\n3. Testing font listing...")
        response = requests.get(f"{base_url}/api/pdf/fonts")
        if response.status_code == 200:
            fonts_data = response.json()
            print(f"✓ Found {fonts_data.get('count', 0)} fonts")
        else:
            print(f"✗ Font listing failed: {response.status_code}")
        
        # Test language support
        print("\n4. Testing language support...")
        response = requests.get(f"{base_url}/api/pdf/test-languages")
        if response.status_code == 200:
            lang_data = response.json()
            supported = lang_data.get('supported_count', 0)
            total = lang_data.get('total_tested', 0)
            print(f"✓ Language support: {supported}/{total} languages supported")
        else:
            print(f"✗ Language test failed: {response.status_code}")
        
        # Test PDF generation
        print("\n5. Testing PDF generation...")
        response = requests.post(
            f"{base_url}/api/pdf/generate",
            json=request_data,
            headers={"Content-Type": "application/json"}
        )
        
        if response.status_code == 200:
            # Save PDF file
            output_file = Path(__file__).parent / "generated_invoice.pdf"
            with open(output_file, 'wb') as f:
                f.write(response.content)
            
            file_size = len(response.content)
            print(f"✓ PDF generated successfully")
            print(f"  File size: {file_size:,} bytes")
            print(f"  Saved to: {output_file}")
            
            # Check headers
            if 'X-Generation-Time-Ms' in response.headers:
                gen_time = response.headers['X-Generation-Time-Ms']
                print(f"  Generation time: {gen_time}ms")
            
            return True
        else:
            print(f"✗ PDF generation failed: {response.status_code}")
            print(response.text)
            return False
    
    except requests.exceptions.ConnectionError:
        print("✗ Could not connect to API server")
        print("Make sure the server is running on http://localhost:8000")
        return False
    except Exception as e:
        print(f"✗ Test failed with error: {e}")
        return False


def test_different_document_types():
    """Test different document types"""
    
    base_url = "http://localhost:8000"
    sample_file = Path(__file__).parent / "sample_request.json"
    
    with open(sample_file, 'r', encoding='utf-8') as f:
        base_request = json.load(f)
    
    document_types = ['invoice', 'credit_note', 'delivery_note']
    
    print("\nTesting different document types...")
    
    for doc_type in document_types:
        print(f"\nTesting {doc_type}...")
        
        # Modify request for document type
        request_data = base_request.copy()
        request_data['type'] = doc_type
        request_data['document_number'] = f"{doc_type.upper()}-2024-001"
        
        try:
            response = requests.post(
                f"{base_url}/api/pdf/generate",
                json=request_data,
                headers={"Content-Type": "application/json"}
            )
            
            if response.status_code == 200:
                output_file = Path(__file__).parent / f"generated_{doc_type}.pdf"
                with open(output_file, 'wb') as f:
                    f.write(response.content)
                
                print(f"✓ {doc_type} generated successfully")
                print(f"  Saved to: {output_file}")
            else:
                print(f"✗ {doc_type} generation failed: {response.status_code}")
        
        except Exception as e:
            print(f"✗ {doc_type} test failed: {e}")


def test_currency_formatting():
    """Test different currencies and locales"""

    base_url = "http://localhost:8000"
    sample_file = Path(__file__).parent / "sample_request.json"

    with open(sample_file, 'r', encoding='utf-8') as f:
        base_request = json.load(f)

    # Test different currencies
    currencies = [
        ('EUR', 'de_DE'),
        ('GBP', 'en_GB'),
        ('JPY', 'ja_JP'),
        ('CNY', 'zh_CN'),
    ]

    print("\nTesting different currencies...")

    for currency, locale in currencies:
        print(f"\nTesting {currency} with locale {locale}...")

        request_data = base_request.copy()
        request_data['locale'] = locale

        # Update currency for all products and totals
        for product in request_data['products']:
            product['currency'] = currency

        request_data['totals']['currency'] = currency
        request_data['document_number'] = f"INV-{currency}-001"

        try:
            response = requests.post(
                f"{base_url}/api/pdf/generate",
                json=request_data,
                headers={"Content-Type": "application/json"}
            )

            if response.status_code == 200:
                output_file = Path(__file__).parent / f"generated_invoice_{currency}.pdf"
                with open(output_file, 'wb') as f:
                    f.write(response.content)

                print(f"✓ {currency} invoice generated successfully")
            else:
                print(f"✗ {currency} invoice failed: {response.status_code}")

        except Exception as e:
            print(f"✗ {currency} test failed: {e}")


def test_background_template():
    """Test background template with remote AWS URL"""

    base_url = "http://localhost:8000"
    sample_file = Path(__file__).parent / "sample_request.json"

    with open(sample_file, 'r', encoding='utf-8') as f:
        base_request = json.load(f)

    print("\nTesting background template with AWS URL...")

    # Test with the actual AWS URL
    request_data = base_request.copy()
    request_data['document_number'] = "INV-AWS-BG-001"

    # Ensure background template is set
    if not request_data.get('config'):
        request_data['config'] = {}

    request_data['config']['background_template'] = "https://drm-file.fra1.digitaloceanspaces.com/invoice_watermark/user_id_2455_1665995537.jpg"

    try:
        response = requests.post(
            f"{base_url}/api/pdf/generate",
            json=request_data,
            headers={"Content-Type": "application/json"}
        )

        if response.status_code == 200:
            output_file = Path(__file__).parent / "generated_invoice_aws_background.pdf"
            with open(output_file, 'wb') as f:
                f.write(response.content)

            file_size = len(response.content)
            print(f"✓ PDF with AWS background generated successfully")
            print(f"  File size: {file_size:,} bytes")
            print(f"  Saved to: {output_file}")
        else:
            print(f"✗ AWS background test failed: {response.status_code}")
            print(response.text)

    except Exception as e:
        print(f"✗ AWS background test failed: {e}")


if __name__ == "__main__":
    print("PDF Generation API Test Suite")
    print("=" * 40)
    
    # Run basic tests
    success = test_pdf_generation()
    
    if success:
        # Run additional tests
        test_different_document_types()
        test_currency_formatting()
        test_background_template()

        print("\n" + "=" * 40)
        print("✓ All tests completed!")
        print("Check the generated PDF files in the examples directory.")
        print("Note: Background template test uses AWS DigitalOcean Spaces URL")
    else:
        print("\n" + "=" * 40)
        print("✗ Basic tests failed. Please check the server and try again.")
        sys.exit(1)
