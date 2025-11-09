"""
Integration tests for API endpoints
"""
import pytest
from fastapi.testclient import TestClient
from api.main import app

client = TestClient(app)


class TestAPIEndpoints:
    """Test API endpoints"""
    
    def test_health_check(self):
        """Test health check endpoint"""
        response = client.get("/health")
        assert response.status_code == 200
        
        data = response.json()
        assert data['status'] == 'healthy'
        assert 'features' in data
        assert 'supported_languages' in data
    
    def test_root_endpoint(self):
        """Test root endpoint"""
        response = client.get("/")
        assert response.status_code == 200
        
        data = response.json()
        assert data['status'] == 'healthy'
        assert 'app' in data
        assert 'version' in data
    
    def test_emergency_check_critical(self):
        """Test emergency check with critical symptoms"""
        response = client.post(
            "/emergency/check",
            json={"text": "I have severe chest pain"}
        )
        assert response.status_code == 200
        
        data = response.json()
        assert data['is_emergency'] is True
        assert data['severity'] == 'critical'
        assert 'details' in data
        assert 'emergency_contacts' in data
    
    def test_emergency_check_non_emergency(self):
        """Test emergency check with non-emergency symptoms"""
        response = client.post(
            "/emergency/check",
            json={"text": "I have a mild headache"}
        )
        assert response.status_code == 200
        
        data = response.json()
        assert data['is_emergency'] is False
    
    def test_medication_check(self):
        """Test medication interaction checker"""
        response = client.post(
            "/medications/check",
            json={
                "medications": ["ibuprofen"],
                "current_medications": ["aspirin"]
            }
        )
        assert response.status_code == 200
        
        data = response.json()
        assert data['success'] is True
        assert 'result' in data
    
    def test_medication_info(self):
        """Test medication information retrieval"""
        response = client.get("/medications/info/aspirin")
        assert response.status_code == 200
        
        data = response.json()
        assert data['found'] is True
        assert 'generic_name' in data
        assert 'warnings' in data


if __name__ == '__main__':
    pytest.main([__file__, '-v'])
