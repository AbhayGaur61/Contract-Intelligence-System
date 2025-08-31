#!/usr/bin/env python3
"""
Simple test script to verify the Contract Intelligence System
Run this after starting the backend, worker, and frontend services
"""

import requests
import time
import json
import os

# Configuration
BASE_URL = "http://localhost:8000"
API_BASE = f"{BASE_URL}/api/v1"

def test_health_check():
    """Test if the backend is running"""
    try:
        response = requests.get(f"{BASE_URL}/")
        if response.status_code == 200:
            print("✅ Backend health check passed")
            return True
        else:
            print(f"❌ Backend health check failed: {response.status_code}")
            return False
    except requests.exceptions.ConnectionError:
        print("❌ Backend is not running. Please start the backend service.")
        return False

def test_contract_upload():
    """Test contract upload functionality"""
    try:
        # Check if sample contract exists
        sample_file = "sample_contract.pdf"
        if not os.path.exists(sample_file):
            print(f"❌ Sample contract file not found: {sample_file}")
            return None
        
        # Upload the contract
        with open(sample_file, 'rb') as f:
            files = {'file': (sample_file, f, 'application/pdf')}
            response = requests.post(f"{API_BASE}/contracts/upload", files=files)
        
        if response.status_code == 200:
            data = response.json()
            print(f"✅ Contract uploaded successfully")
            print(f"   Contract ID: {data['contract_id']}")
            print(f"   Task ID: {data['task_id']}")
            print(f"   Status: {data['status']}")
            return data['contract_id']
        else:
            print(f"❌ Contract upload failed: {response.status_code}")
            print(f"   Response: {response.text}")
            return None
            
    except Exception as e:
        print(f"❌ Error during contract upload: {e}")
        return None

def test_contract_status(contract_id):
    """Test contract status checking"""
    try:
        response = requests.get(f"{API_BASE}/contracts/{contract_id}/status")
        if response.status_code == 200:
            data = response.json()
            print(f"✅ Contract status retrieved")
            print(f"   Status: {data.get('status', 'unknown')}")
            print(f"   Progress: {data.get('progress', 'unknown')}")
            return data
        else:
            print(f"❌ Failed to get contract status: {response.status_code}")
            return None
    except Exception as e:
        print(f"❌ Error getting contract status: {e}")
        return None

def test_contract_data(contract_id):
    """Test retrieving parsed contract data"""
    try:
        response = requests.get(f"{API_BASE}/contracts/{contract_id}")
        if response.status_code == 200:
            data = response.json()
            print(f"✅ Contract data retrieved")
            print(f"   Overall Score: {data.get('overall_score', 'N/A')}")
            print(f"   Status: {data.get('processing_status', 'N/A')}")
            return data
        else:
            print(f"❌ Failed to get contract data: {response.status_code}")
            return None
    except Exception as e:
        print(f"❌ Error getting contract data: {e}")
            return None

def test_contract_list():
    """Test contract listing functionality"""
    try:
        response = requests.get(f"{API_BASE}/contracts")
        if response.status_code == 200:
            data = response.json()
            print(f"✅ Contract list retrieved")
            print(f"   Total contracts: {data.get('total', 0)}")
            print(f"   Page: {data.get('page', 0)}")
            return data
        else:
            print(f"❌ Failed to get contract list: {response.status_code}")
            return None
    except Exception as e:
        print(f"❌ Error getting contract list: {e}")
        return None

def test_contract_statistics():
    """Test contract statistics endpoint"""
    try:
        response = requests.get(f"{API_BASE}/contracts/stats/summary")
        if response.status_code == 200:
            data = response.json()
            print(f"✅ Contract statistics retrieved")
            print(f"   Total contracts: {data.get('total_contracts', 0)}")
            print(f"   Average score: {data.get('average_score', 'N/A')}")
            return data
        else:
            print(f"❌ Failed to get contract statistics: {response.status_code}")
            return None
    except Exception as e:
        print(f"❌ Error getting contract statistics: {e}")
            return None

def test_scoring_analysis():
    """Test contract scoring and gap analysis"""
    try:
        analysis_request = {
            "contract_text": "This is a sample contract with payment terms Net 30 and contract value $10,000",
            "required_clauses": ["payment terms", "contract value", "parties", "SLA"]
        }
        
        response = requests.post(f"{API_BASE}/scoring/analyze", json=analysis_request)
        if response.status_code == 200:
            data = response.json()
            print(f"✅ Contract analysis completed")
            print(f"   Score: {data.get('score', 'N/A')}")
            print(f"   Missing clauses: {data.get('missing_clauses', [])}")
            return data
        else:
            print(f"❌ Failed to analyze contract: {response.status_code}")
            return None
    except Exception as e:
        print(f"❌ Error during contract analysis: {e}")
        return None

def main():
    """Run all tests"""
    print("🚀 Starting Contract Intelligence System Tests")
    print("=" * 50)
    
    # Test 1: Health check
    if not test_health_check():
        print("\n❌ System is not ready. Please ensure all services are running.")
        return
    
    print("\n" + "=" * 50)
    
    # Test 2: Contract upload
    contract_id = test_contract_upload()
    if not contract_id:
        print("\n❌ Contract upload failed. Cannot continue testing.")
        return
    
    print("\n" + "=" * 50)
    
    # Test 3: Contract status
    print("⏳ Waiting for contract processing to start...")
    time.sleep(2)
    test_contract_status(contract_id)
    
    print("\n" + "=" * 50)
    
    # Test 4: Contract list
    test_contract_list()
    
    print("\n" + "=" * 50)
    
    # Test 5: Contract statistics
    test_contract_statistics()
    
    print("\n" + "=" * 50)
    
    # Test 6: Scoring analysis
    test_scoring_analysis()
    
    print("\n" + "=" * 50)
    
    # Test 7: Wait and check final status
    print("⏳ Waiting for contract processing to complete...")
    print("   (This may take a few minutes depending on the contract complexity)")
    
    max_wait = 300  # 5 minutes
    wait_time = 0
    while wait_time < max_wait:
        time.sleep(10)
        wait_time += 10
        
        status_data = test_contract_status(contract_id)
        if status_data and status_data.get('status') == 'completed':
            print(f"✅ Contract processing completed in {wait_time} seconds")
            break
        elif status_data and status_data.get('status') == 'failed':
            print(f"❌ Contract processing failed")
            break
    
    if wait_time >= max_wait:
        print("⏰ Timeout waiting for contract processing")
    
    print("\n" + "=" * 50)
    
    # Test 8: Final contract data
    if wait_time < max_wait:
        test_contract_data(contract_id)
    
    print("\n" + "=" * 50)
    print("🎉 All tests completed!")
    print("\n📋 Next steps:")
    print("1. Check the frontend at http://localhost:3000")
    print("2. View API documentation at http://localhost:8000/docs")
    print("3. Monitor worker logs for processing details")

if __name__ == "__main__":
    main()
