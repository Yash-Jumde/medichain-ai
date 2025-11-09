"""
Unit tests for Emergency Detector
"""
import pytest
from services.emergency_detector import emergency_detector


class TestEmergencyDetector:
    """Test cases for emergency detection"""
    
    def test_critical_emergency_chest_pain(self):
        """Test detection of critical emergency - chest pain"""
        text = "I have severe chest pain and difficulty breathing"
        is_emergency, severity, details = emergency_detector.detect_emergency(text)
        
        assert is_emergency is True
        assert severity == 'critical'
        assert 'message' in details
        assert 'IMMEDIATE' in details['message']
    
    def test_critical_emergency_heart_attack(self):
        """Test detection of heart attack"""
        text = "I think I'm having a heart attack"
        is_emergency, severity, details = emergency_detector.detect_emergency(text)
        
        assert is_emergency is True
        assert severity == 'critical'
        assert 'phone' in details
    
    def test_urgent_emergency_difficulty_breathing(self):
        """Test urgent emergency detection"""
        text = "I'm having difficulty breathing"
        is_emergency, severity, details = emergency_detector.detect_emergency(text)
        
        assert is_emergency is True
        assert severity == 'urgent'
        assert 'action' in details
    
    def test_moderate_emergency_broken_bone(self):
        """Test moderate emergency detection"""
        text = "I think I have a broken bone"
        is_emergency, severity, details = emergency_detector.detect_emergency(text)
        
        assert is_emergency is True
        assert severity == 'moderate'
    
    def test_no_emergency(self):
        """Test non-emergency symptoms"""
        text = "I have a mild headache and feel tired"
        is_emergency, severity, details = emergency_detector.detect_emergency(text)
        
        assert is_emergency is False
        assert severity is None
        assert details == {}
    
    def test_emergency_contacts(self):
        """Test emergency contact retrieval"""
        contacts = emergency_detector.get_emergency_contacts('India')
        
        assert 'emergency' in contacts
        assert contacts['emergency'] == '112'
        assert 'ambulance' in contacts
    
    def test_critical_instructions_stroke(self):
        """Test specific instructions for stroke"""
        text = "symptoms of stroke"
        is_emergency, severity, details = emergency_detector.detect_emergency(text)
        
        assert is_emergency is True
        assert 'instructions' in details
        assert len(details['instructions']) > 0


if __name__ == '__main__':
    pytest.main([__file__, '-v'])
