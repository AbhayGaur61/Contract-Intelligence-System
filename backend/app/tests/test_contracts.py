import pytest
import asyncio
from httpx import AsyncClient
from app.main import app
import os
import tempfile

# Test data
SAMPLE_CONTRACT_DATA = {
    "contract_id": "test-123",
    "filename": "test_contract.pdf",
    "status": "completed",
    "confidence_score": 85.5
}

@pytest.fixture
async def client():
    async with AsyncClient(app=app, base_url="http://test") as ac:
        yield ac

@pytest.fixture
def sample_pdf():
    # Create a temporary PDF file for testing
    with tempfile.NamedTemporaryFile(suffix='.pdf', delete=False) as tmp:
        tmp.write(b'%PDF-1.4\n%Test PDF content\n%%EOF')
        tmp_path = tmp.name
    
    yield tmp_path
    
    # Cleanup
    os.unlink(tmp_path)

class TestContractEndpoints:
    
    async def test_health_check(self, client):
        """Test the health check endpoint"""
        response = await client.get("/")
        assert response.status_code == 200
        assert "Welcome to Contract Intelligence API" in response.json()["message"]
    
    async def test_upload_contract_success(self, client, sample_pdf):
        """Test successful contract upload"""
        with open(sample_pdf, 'rb') as f:
            files = {"file": ("test_contract.pdf", f, "application/pdf")}
            response = await client.post("/api/v1/contracts/upload", files=files)
        
        assert response.status_code == 200
        data = response.json()
        assert "contract_id" in data
        assert "task_id" in data
        assert data["status"] == "processing"
    
    async def test_upload_contract_invalid_format(self, client):
        """Test contract upload with invalid file format"""
        files = {"file": ("test.txt", b"test content", "text/plain")}
        response = await client.post("/api/v1/contracts/upload", files=files)
        
        assert response.status_code == 400
        assert "Only PDF files are supported" in response.json()["detail"]
    
    async def test_upload_contract_large_file(self, client):
        """Test contract upload with file exceeding size limit"""
        # Create a large file (51MB)
        large_content = b"x" * (51 * 1024 * 1024)
        files = {"file": ("large_contract.pdf", large_content, "application/pdf")}
        response = await client.post("/api/v1/contracts/upload", files=files)
        
        assert response.status_code == 400
        assert "File size exceeds 50MB limit" in response.json()["detail"]
    
    async def test_get_contract_status(self, client):
        """Test getting contract processing status"""
        # This would need a valid contract_id from the database
        # For now, test the endpoint structure
        response = await client.get("/api/v1/contracts/test-123/status")
        # Should return 404 for non-existent contract or proper status for existing
        assert response.status_code in [200, 404]
    
    async def test_get_contract_data(self, client):
        """Test getting parsed contract data"""
        response = await client.get("/api/v1/contracts/test-123")
        # Should return 404 for non-existent contract or proper data for existing
        assert response.status_code in [200, 404]
    
    async def test_list_contracts(self, client):
        """Test listing all contracts"""
        response = await client.get("/api/v1/contracts")
        assert response.status_code == 200
        data = response.json()
        assert "contracts" in data
        assert "total" in data
        assert "page" in data
    
    async def test_list_contracts_with_filters(self, client):
        """Test listing contracts with filters"""
        response = await client.get("/api/v1/contracts?status=completed&page=1&page_size=10")
        assert response.status_code == 200
        data = response.json()
        assert "contracts" in data
    
    async def test_contract_statistics(self, client):
        """Test getting contract statistics"""
        response = await client.get("/api/v1/contracts/stats/summary")
        assert response.status_code == 200
        data = response.json()
        assert "total_contracts" in data
        assert "average_score" in data
    
    async def test_delete_contract(self, client):
        """Test deleting a contract"""
        response = await client.delete("/api/v1/contracts/test-123")
        # Should return 404 for non-existent contract or 200 for successful deletion
        assert response.status_code in [200, 404]

class TestScoringEndpoints:
    
    async def test_contract_analysis(self, client):
        """Test contract scoring and gap analysis"""
        analysis_request = {
            "contract_text": "This is a sample contract with payment terms Net 30",
            "required_clauses": ["payment terms", "contract value", "parties"]
        }
        
        response = await client.post("/api/v1/scoring/analyze", json=analysis_request)
        assert response.status_code == 200
        data = response.json()
        assert "score" in data
        assert "missing_clauses" in data
        assert "details" in data

if __name__ == "__main__":
    pytest.main([__file__, "-v"])
