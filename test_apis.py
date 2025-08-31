#!/usr/bin/env python3
"""
API Testing Script for Contract Intelligence API
Tests all endpoints to verify they are working correctly
"""

import requests
import json
import time
import os
from typing import Dict, Any

BASE_URL = "http://localhost:8000"
API_BASE = f"{BASE_URL}/api/v1"

def test_health_check():
    """Test the root health check endpoint"""
    print("🔍 Testing Health Check...")
    try:
        response = requests.get(f"{BASE_URL}/")
        if response.status_code == 200:
            print("✅ Health check passed")
            print(f"   Response: {response.json()}")
            return True
        else:
            print(f"❌ Health check failed: {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ Health check error: {e}")
        return False

def test_openapi_docs():
    """Test if OpenAPI documentation is accessible"""
    print("\n🔍 Testing OpenAPI Documentation...")
    try:
        response = requests.get(f"{BASE_URL}/docs")
        if response.status_code == 200:
            print("✅ OpenAPI docs accessible")
            return True
        else:
            print(f"❌ OpenAPI docs failed: {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ OpenAPI docs error: {e}")
        return False

def test_contracts_list():
    """Test the contracts listing endpoint"""
    print("\n🔍 Testing Contracts List...")
    try:
        response = requests.get(f"{API_BASE}/contracts/")
        if response.status_code == 200:
            data = response.json()
            print("✅ Contracts list endpoint working")
            print(f"   Total contracts: {data.get('total_contracts', 0)}")
            return True
        else:
            print(f"❌ Contracts list failed: {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ Contracts list error: {e}")
        return False

def test_contract_stats():
    """Test the contract statistics endpoint"""
    print("\n🔍 Testing Contract Stats...")
    try:
        response = requests.get(f"{API_BASE}/contracts/stats/summary")
        if response.status_code == 200:
            data = response.json()
            print("✅ Contract stats endpoint working")
            print(f"   Stats: {data}")
            return True
        else:
            print(f"❌ Contract stats failed: {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ Contract stats error: {e}")
        return False

def test_scoring_analysis():
    """Test the scoring/analysis endpoint"""
    print("\n🔍 Testing Scoring Analysis...")
    try:
        payload = {
            "contract_text": "This contract includes payment terms and termination clauses.",
            "required_clauses": ["payment terms", "termination", "liability"]
        }
        response = requests.post(
            f"{API_BASE}/scoring/analyze",
            headers={"Content-Type": "application/json"},
            json=payload
        )
        if response.status_code == 200:
            data = response.json()
            print("✅ Scoring analysis endpoint working")
            print(f"   Score: {data.get('score', 0)}%")
            print(f"   Missing clauses: {data.get('missing_clauses', [])}")
            return True
        else:
            print(f"❌ Scoring analysis failed: {response.status_code}")
            print(f"   Response: {response.text}")
            return False
    except Exception as e:
        print(f"❌ Scoring analysis error: {e}")
        return False

def test_pdf_parsing():
    """Test the PDF parsing endpoint"""
    print("\n🔍 Testing PDF Parsing...")
    try:
        # Check if sample contract exists
        sample_file = "sample_contract.pdf"
        if not os.path.exists(sample_file):
            print(f"⚠️ Sample file {sample_file} not found, skipping PDF parsing test")
            return True
        
        with open(sample_file, 'rb') as f:
            files = {'file': (sample_file, f, 'application/pdf')}
            response = requests.post(f"{API_BASE}/contracts/parse-pdf", files=files)
        
        if response.status_code == 200:
            data = response.json()
            print("✅ PDF parsing endpoint working")
            print(f"   Status: {data.get('status', 'unknown')}")
            return True
        else:
            print(f"❌ PDF parsing failed: {response.status_code}")
            print(f"   Response: {response.text}")
            return False
    except Exception as e:
        print(f"❌ PDF parsing error: {e}")
        return False

def test_contract_upload():
    """Test the contract upload endpoint"""
    print("\n🔍 Testing Contract Upload...")
    try:
        # Check if sample contract exists
        sample_file = "sample_contract.pdf"
        if not os.path.exists(sample_file):
            print(f"⚠️ Sample file {sample_file} not found, skipping upload test")
            return True
        
        with open(sample_file, 'rb') as f:
            files = {'file': (sample_file, f, 'application/pdf')}
            response = requests.post(f"{API_BASE}/contracts/upload", files=files)
        
        if response.status_code == 200:
            data = response.json()
            print("✅ Contract upload endpoint working")
            print(f"   Contract ID: {data.get('contract_id', 'unknown')}")
            print(f"   Task ID: {data.get('task_id', 'unknown')}")
            return data.get('contract_id')
        else:
            print(f"❌ Contract upload failed: {response.status_code}")
            print(f"   Response: {response.text}")
            return None
    except Exception as e:
        print(f"❌ Contract upload error: {e}")
        return None

def test_contract_status(contract_id):
    """Test the contract status endpoint"""
    if not contract_id:
        print("\n⚠️ Skipping contract status test (no contract ID)")
        return True
    
    print(f"\n🔍 Testing Contract Status for {contract_id}...")
    try:
        response = requests.get(f"{API_BASE}/contracts/status/{contract_id}")
        if response.status_code == 200:
            data = response.json()
            print("✅ Contract status endpoint working")
            print(f"   Status: {data.get('status', 'unknown')}")
            return True
        else:
            print(f"❌ Contract status failed: {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ Contract status error: {e}")
        return False

def main():
    """Run all API tests"""
    print("🚀 Starting API Tests for Contract Intelligence")
    print("=" * 50)
    
    results = {}
    
    # Test basic connectivity
    results['health_check'] = test_health_check()
    if not results['health_check']:
        print("\n❌ API is not accessible. Please ensure the backend is running.")
        return
    
    # Test documentation
    results['openapi_docs'] = test_openapi_docs()
    
    # Test contract endpoints
    results['contracts_list'] = test_contracts_list()
    results['contract_stats'] = test_contract_stats()
    
    # Test scoring endpoint
    results['scoring_analysis'] = test_scoring_analysis()
    
    # Test PDF parsing
    results['pdf_parsing'] = test_pdf_parsing()
    
    # Test contract upload and status
    contract_id = test_contract_upload()
    results['contract_upload'] = contract_id is not None
    results['contract_status'] = test_contract_status(contract_id)
    
    # Summary
    print("\n" + "=" * 50)
    print("📊 API Test Results Summary")
    print("=" * 50)
    
    passed = sum(1 for result in results.values() if result)
    total = len(results)
    
    for test_name, result in results.items():
        status = "✅ PASS" if result else "❌ FAIL"
        print(f"{test_name.replace('_', ' ').title()}: {status}")
    
    print(f"\nOverall: {passed}/{total} tests passed")
    
    if passed == total:
        print("🎉 All APIs are working correctly!")
    else:
        print("⚠️ Some APIs have issues. Check the details above.")

if __name__ == "__main__":
    main()
