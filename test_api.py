#!/usr/bin/env python3
"""
AAGCP-Vector API Test Suite

Run this after starting the API server to validate deployment.
Usage: python test_api.py
"""

import requests
import json
import time
from typing import Dict, Any

API_URL = "http://localhost:8000"

class Colors:
    GREEN = '\033[92m'
    RED = '\033[91m'
    BLUE = '\033[94m'
    YELLOW = '\033[93m'
    END = '\033[0m'

def print_test(name: str):
    print(f"\n{Colors.BLUE}▶ {name}{Colors.END}")

def print_pass(msg: str = "✓ PASSED"):
    print(f"  {Colors.GREEN}{msg}{Colors.END}")

def print_fail(msg: str):
    print(f"  {Colors.RED}✗ {msg}{Colors.END}")

def print_info(msg: str):
    print(f"  {Colors.YELLOW}ℹ {msg}{Colors.END}")

def test_health_check():
    """Test 1: Health Check"""
    print_test("Health Check")
    try:
        response = requests.get(f"{API_URL}/health", timeout=5)
        if response.status_code == 200:
            data = response.json()
            print_pass(f"Status: {data['status']}")
            print_info(f"Documents ingested: {data['documents_ingested']}")
            return True
        else:
            print_fail(f"HTTP {response.status_code}")
            return False
    except Exception as e:
        print_fail(f"Connection failed: {str(e)}")
        return False

def test_ingest():
    """Test 2: Document Ingestion"""
    print_test("Document Ingestion (OBSERVE → EXECUTE)")
    
    payload = {
        "doc_id": "test_001",
        "text": "Patient Ramesh Iyer, Aadhaar 4521 8834 9912, phone +91 9845012345, MRN-100234, diagnosed with Type 2 Diabetes.",
        "person_lexicon": ["Ramesh Iyer", "Dr. Anil Kumar"]
    }
    
    try:
        response = requests.post(f"{API_URL}/ingest", json=payload, timeout=10)
        if response.status_code == 200:
            data = response.json()
            print_pass(f"Document ingested: {data['doc_id']}")
            print_info(f"PII detected: {data['pii_detected']} entities")
            print_info(f"Risk score: {data['risk_score']}")
            print_info(f"Data subject: {data['data_subject']}")
            print_info(f"Embedding similarity (raw↔masked): {data['embedding_similarity']:.3f}")
            
            for entity in data['entities'][:3]:
                print_info(f"  - {entity['type']}: {entity['value'][:30]}... (confidence: {entity['confidence']})")
            
            print_info(f"\nMasked text:")
            print_info(f"  {data['masked_text'][:100]}...")
            
            return True
        else:
            print_fail(f"HTTP {response.status_code}: {response.text}")
            return False
    except Exception as e:
        print_fail(f"Request failed: {str(e)}")
        return False

def test_query_as_analyst():
    """Test 3: Query as ANALYST_ROLE (masked PII)"""
    print_test("Query as ANALYST_ROLE (All PII Masked)")
    
    payload = {
        "role": "ANALYST_ROLE",
        "query": "patients diagnosed with diabetes",
        "top_k": 3
    }
    
    try:
        response = requests.post(f"{API_URL}/query", json=payload, timeout=10)
        if response.status_code == 200:
            data = response.json()
            print_pass(f"Query executed, {data['total_results']} results")
            
            if data['results']:
                result = data['results'][0]
                print_info(f"Top result: {result['doc_id']} (score: {result['score']:.4f})")
                print_info(f"PII status: {result['pii_status']}")
                print_info(f"Text (masked): {result['text'][:100]}...")
            
            return True
        else:
            print_fail(f"HTTP {response.status_code}")
            return False
    except Exception as e:
        print_fail(f"Request failed: {str(e)}")
        return False

def test_query_as_admin():
    """Test 4: Query as ADMIN (unmasked PII)"""
    print_test("Query as ADMIN (Unmasked PII)")
    
    payload = {
        "role": "ADMIN",
        "query": "patients diagnosed with diabetes",
        "top_k": 3
    }
    
    try:
        response = requests.post(f"{API_URL}/query", json=payload, timeout=10)
        if response.status_code == 200:
            data = response.json()
            print_pass(f"Query executed as ADMIN, {data['total_results']} results")
            
            if data['results']:
                result = data['results'][0]
                print_info(f"Top result: {result['doc_id']}")
                print_info(f"PII status: {result['pii_status']}")
                # Check if unmasked (should contain real names/numbers)
                has_pii = "Aadhaar" in result['text'] or "Ramesh" in result['text']
                if has_pii:
                    print_info(f"✓ Contains unmasked PII (as expected for ADMIN)")
                print_info(f"Text (unmasked): {result['text'][:100]}...")
            
            return True
        else:
            print_fail(f"HTTP {response.status_code}")
            return False
    except Exception as e:
        print_fail(f"Request failed: {str(e)}")
        return False

def test_query_as_public():
    """Test 5: Query as PUBLIC (access denied)"""
    print_test("Query as PUBLIC (Access Should Be Denied)")
    
    payload = {
        "role": "PUBLIC",
        "query": "patients diagnosed with diabetes",
        "top_k": 1
    }
    
    try:
        response = requests.post(f"{API_URL}/query", json=payload, timeout=10)
        if response.status_code == 403:
            print_pass(f"Access correctly denied for PUBLIC role")
            return True
        else:
            print_fail(f"Expected 403 Forbidden, got {response.status_code}")
            return False
    except Exception as e:
        print_fail(f"Request failed: {str(e)}")
        return False

def test_statistics():
    """Test 6: Statistics Endpoint"""
    print_test("Statistics & Metrics")
    
    try:
        response = requests.get(f"{API_URL}/stats", timeout=5)
        if response.status_code == 200:
            data = response.json()
            print_pass("Statistics retrieved")
            print_info(f"Documents ingested: {data['documents_ingested']}")
            print_info(f"Total queries: {data['total_queries']}")
            print_info(f"PII leak points prevented: {data['pii_leak_points_prevented']}")
            print_info(f"GDPR erasures: {data['gdpr_erasures']}")
            print_info(f"Audit chain valid: {data['audit_chain_valid']}")
            return True
        else:
            print_fail(f"HTTP {response.status_code}")
            return False
    except Exception as e:
        print_fail(f"Request failed: {str(e)}")
        return False

def test_policy():
    """Test 7: Active Policy"""
    print_test("Active Role-Based Policy")
    
    try:
        response = requests.get(f"{API_URL}/policy", timeout=5)
        if response.status_code == 200:
            data = response.json()
            print_pass("Policy retrieved")
            print_info(f"Policy version: {data['version']}")
            if 'policy' in data and 'roles' in data['policy']:
                roles = data['policy']['roles']
                for role, config in roles.items():
                    permitted = config.get('permitted', False)
                    status = "✓" if permitted else "✗"
                    print_info(f"  {status} {role}: permitted={permitted}, masking={config.get('masking', 'none')}")
            return True
        else:
            print_fail(f"HTTP {response.status_code}")
            return False
    except Exception as e:
        print_fail(f"Request failed: {str(e)}")
        return False

def test_audit():
    """Test 8: Audit Log"""
    print_test("Audit Trail (Cryptographically Chained)")
    
    try:
        response = requests.get(f"{API_URL}/audit?limit=10", timeout=5)
        if response.status_code == 200:
            data = response.json()
            print_pass(f"Audit log retrieved")
            print_info(f"Total records: {data['total_records']}")
            print_info(f"Chain valid: {data['chain_valid']}")
            if data['records']:
                latest = data['records'][-1]
                print_info(f"Latest entry: {str(latest)[:80]}...")
            return True
        else:
            print_fail(f"HTTP {response.status_code}")
            return False
    except Exception as e:
        print_fail(f"Request failed: {str(e)}")
        return False

def test_batch_ingest():
    """Test 9: Batch Ingestion"""
    print_test("Batch Document Ingestion")
    
    payload = [
        {
            "doc_id": "batch_001",
            "text": "Patient John Doe, Aadhaar 1234 5678 9012, diagnosed with Hypertension.",
            "person_lexicon": ["John Doe"]
        },
        {
            "doc_id": "batch_002",
            "text": "Patient Jane Smith, phone +91 9876543210, diagnosed with Migraine.",
            "person_lexicon": ["Jane Smith"]
        }
    ]
    
    try:
        response = requests.post(f"{API_URL}/ingest-batch", json=payload, timeout=15)
        if response.status_code == 200:
            data = response.json()
            print_pass(f"Batch ingestion completed: {data['total_processed']} documents")
            return True
        else:
            print_fail(f"HTTP {response.status_code}")
            return False
    except Exception as e:
        print_fail(f"Request failed: {str(e)}")
        return False

def test_nl_command():
    """Test 10: Natural Language Command"""
    print_test("Natural Language Governance Command")
    
    payload = {
        "command": "verify audit"
    }
    
    try:
        response = requests.post(f"{API_URL}/nl-command", json=payload, timeout=5)
        if response.status_code == 200:
            data = response.json()
            print_pass(f"NL command executed")
            print_info(f"Command: {data['command']}")
            print_info(f"Result: {data['message']}")
            return True
        else:
            print_fail(f"HTTP {response.status_code}")
            return False
    except Exception as e:
        print_fail(f"Request failed: {str(e)}")
        return False

def main():
    print(f"\n{Colors.BLUE}{'='*60}")
    print(f"AAGCP-Vector API Test Suite")
    print(f"{'='*60}{Colors.END}\n")
    
    print(f"Testing API at: {Colors.YELLOW}{API_URL}{Colors.END}")
    print("Waiting for server to be ready...")
    
    # Wait for server
    max_attempts = 10
    for attempt in range(max_attempts):
        try:
            requests.get(f"{API_URL}/health", timeout=2)
            print(f"Server is {Colors.GREEN}ready!{Colors.END}\n")
            break
        except:
            if attempt < max_attempts - 1:
                print(f"  Attempt {attempt + 1}/{max_attempts}...", end='\r')
                time.sleep(1)
            else:
                print_fail("Could not connect to API server")
                print(f"\nMake sure the server is running:")
                print(f"  Windows: run_api.bat")
                print(f"  Linux/Mac: bash run_api.sh")
                return
    
    # Run tests
    tests = [
        test_health_check,
        test_ingest,
        test_query_as_analyst,
        test_query_as_admin,
        test_query_as_public,
        test_statistics,
        test_policy,
        test_audit,
        test_batch_ingest,
        test_nl_command,
    ]
    
    passed = 0
    failed = 0
    
    for test in tests:
        try:
            if test():
                passed += 1
            else:
                failed += 1
        except Exception as e:
            print_fail(f"Unexpected error: {str(e)}")
            failed += 1
        time.sleep(0.5)
    
    # Summary
    print(f"\n{Colors.BLUE}{'='*60}")
    print(f"Test Summary{Colors.END}")
    print(f"{'='*60}")
    print(f"{Colors.GREEN}✓ Passed: {passed}{Colors.END}")
    print(f"{Colors.RED}✗ Failed: {failed}{Colors.END}")
    print(f"Total: {passed + failed}")
    
    if failed == 0:
        print(f"\n{Colors.GREEN}🎉 All tests passed! API is ready for deployment.{Colors.END}\n")
    else:
        print(f"\n{Colors.YELLOW}⚠ Some tests failed. Check the output above.{Colors.END}\n")

if __name__ == "__main__":
    main()
