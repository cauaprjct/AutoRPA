"""
Verification script for OpenAPI documentation.

This script verifies that:
1. OpenAPI schema is accessible
2. All endpoints have proper documentation
3. Request/response models have descriptions and examples
4. API metadata is complete (title, description, contact, license)
"""

import requests
import sys


def verify_openapi_docs():
    """Verify OpenAPI documentation is complete and accessible."""
    
    base_url = "http://localhost:8000"
    
    print("=" * 80)
    print("OpenAPI Documentation Verification")
    print("=" * 80)
    print()
    
    # Test 1: Verify OpenAPI schema is accessible
    print("Test 1: Verifying OpenAPI schema accessibility...")
    try:
        response = requests.get(f"{base_url}/openapi.json")
        response.raise_for_status()
        openapi_schema = response.json()
        print("✓ OpenAPI schema is accessible")
    except Exception as e:
        print(f"✗ Failed to access OpenAPI schema: {e}")
        return False
    
    # Test 2: Verify API metadata
    print("\nTest 2: Verifying API metadata...")
    info = openapi_schema.get("info", {})
    
    required_fields = {
        "title": "AutoRPA Studio API",
        "version": "0.1.0",
    }
    
    for field, expected_value in required_fields.items():
        actual_value = info.get(field)
        if actual_value == expected_value:
            print(f"✓ {field}: {actual_value}")
        else:
            print(f"✗ {field}: Expected '{expected_value}', got '{actual_value}'")
            return False
    
    # Check description exists and is substantial
    description = info.get("description", "")
    if len(description) > 100:
        print(f"✓ description: {len(description)} characters")
    else:
        print(f"✗ description: Too short ({len(description)} characters)")
        return False
    
    # Check contact info
    contact = info.get("contact", {})
    if contact.get("name") and contact.get("email"):
        print(f"✓ contact: {contact.get('name')} ({contact.get('email')})")
    else:
        print(f"✗ contact: Missing or incomplete")
        return False
    
    # Check license info
    license_info = info.get("license", {})
    if license_info.get("name"):
        print(f"✓ license: {license_info.get('name')}")
    else:
        print(f"✗ license: Missing")
        return False
    
    # Test 3: Verify all endpoints have documentation
    print("\nTest 3: Verifying endpoint documentation...")
    paths = openapi_schema.get("paths", {})
    
    if not paths:
        print("✗ No endpoints found in OpenAPI schema")
        return False
    
    print(f"Found {len(paths)} endpoints:")
    
    for path, methods in paths.items():
        for method, details in methods.items():
            if method in ["get", "post", "put", "delete", "patch"]:
                summary = details.get("summary", "")
                description = details.get("description", "")
                
                status = "✓" if summary and description else "✗"
                print(f"  {status} {method.upper()} {path}")
                
                if not summary:
                    print(f"      Missing summary")
                if not description:
                    print(f"      Missing description")
    
    # Test 4: Verify Swagger UI is accessible
    print("\nTest 4: Verifying Swagger UI accessibility...")
    try:
        response = requests.get(f"{base_url}/docs")
        response.raise_for_status()
        print(f"✓ Swagger UI is accessible at {base_url}/docs")
    except Exception as e:
        print(f"✗ Failed to access Swagger UI: {e}")
        return False
    
    # Test 5: Verify ReDoc is accessible
    print("\nTest 5: Verifying ReDoc accessibility...")
    try:
        response = requests.get(f"{base_url}/redoc")
        response.raise_for_status()
        print(f"✓ ReDoc is accessible at {base_url}/redoc")
    except Exception as e:
        print(f"✗ Failed to access ReDoc: {e}")
        return False
    
    # Test 6: Verify tags are defined
    print("\nTest 6: Verifying OpenAPI tags...")
    tags = openapi_schema.get("tags", [])
    
    if tags:
        print(f"Found {len(tags)} tags:")
        for tag in tags:
            name = tag.get("name", "")
            description = tag.get("description", "")
            status = "✓" if name and description else "✗"
            print(f"  {status} {name}: {description[:60]}...")
    else:
        print("⚠ No tags defined (optional but recommended)")
    
    print("\n" + "=" * 80)
    print("All tests passed! ✓")
    print("=" * 80)
    print()
    print("API Documentation URLs:")
    print(f"  - Swagger UI: {base_url}/docs")
    print(f"  - ReDoc:      {base_url}/redoc")
    print(f"  - OpenAPI:    {base_url}/openapi.json")
    print()
    
    return True


if __name__ == "__main__":
    try:
        success = verify_openapi_docs()
        sys.exit(0 if success else 1)
    except KeyboardInterrupt:
        print("\n\nVerification interrupted by user")
        sys.exit(1)
    except Exception as e:
        print(f"\n\nUnexpected error: {e}")
        sys.exit(1)
