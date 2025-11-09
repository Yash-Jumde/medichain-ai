from typing import Dict, List, Tuple
from config.settings import settings
import re

class EmergencyDetector:
    """Detects emergency situations from symptoms and provides immediate guidance"""
    
    def __init__(self):
        self.emergency_keywords = settings.emergency_keywords_list
        
        # Emergency patterns with severity levels
        self.emergency_patterns = {
            'critical': [
                'chest pain',
                'heart attack',
                'stroke',
                'severe bleeding',
                'unconscious',
                'not breathing',
                'no pulse',
                'suicide',
                'overdose'
            ],
            'urgent': [
                'difficulty breathing',
                'severe headache',
                'high fever',
                'severe pain',
                'confusion',
                'seizure',
                'paralysis',
                'vision loss'
            ],
            'moderate': [
                'persistent vomiting',
                'severe diarrhea',
                'dehydration',
                'broken bone',
                'deep cut',
                'allergic reaction'
            ]
        }
    
    def detect_emergency(self, text: str) -> Tuple[bool, str, Dict]:
        """
        Detect if text contains emergency symptoms
        Returns: (is_emergency, severity_level, details)
        """
        text_lower = text.lower()
        
        # Check critical emergencies first
        for severity in ['critical', 'urgent', 'moderate']:
            for pattern in self.emergency_patterns[severity]:
                if pattern in text_lower:
                    return True, severity, self._get_emergency_response(pattern, severity)
        
        return False, None, {}
    
    def _get_emergency_response(self, keyword: str, severity: str) -> Dict:
        """Generate appropriate emergency response"""
        
        responses = {
            'critical': {
                'message': '🚨 IMMEDIATE EMERGENCY DETECTED',
                'action': 'CALL EMERGENCY SERVICES IMMEDIATELY',
                'phone': {
                    'India': '112 or 108',
                    'USA': '911',
                    'UK': '999',
                    'Global': '112'
                },
                'instructions': self._get_critical_instructions(keyword)
            },
            'urgent': {
                'message': '⚠️ URGENT MEDICAL ATTENTION NEEDED',
                'action': 'Seek immediate medical care at the nearest emergency room',
                'instructions': 'Do not wait for an appointment. Go to ER now.'
            },
            'moderate': {
                'message': '⚡ Medical attention recommended',
                'action': 'Contact your doctor or visit urgent care within 24 hours',
                'instructions': 'Monitor symptoms closely. Seek care promptly.'
            }
        }
        
        response = responses.get(severity, responses['moderate'])
        response['severity'] = severity
        response['detected_symptom'] = keyword
        
        return response
    
    def _get_critical_instructions(self, keyword: str) -> List[str]:
        """Get specific first aid instructions for critical emergencies"""
        
        instructions = {
            'chest pain': [
                'Call emergency services immediately',
                'Have person sit down and rest',
                'Loosen tight clothing',
                'If person has nitroglycerin, help them take it',
                'If unconscious and not breathing, start CPR'
            ],
            'heart attack': [
                'Call emergency services immediately',
                'Have person chew aspirin (if not allergic)',
                'Keep person calm and seated',
                'Loosen tight clothing',
                'Monitor breathing and pulse'
            ],
            'stroke': [
                'Call emergency services immediately',
                'Note the time symptoms started',
                'Keep person comfortable and calm',
                'Do NOT give food, drink, or medication',
                'If unconscious, place in recovery position'
            ],
            'difficulty breathing': [
                'Call emergency services immediately',
                'Help person sit upright',
                'Loosen tight clothing',
                'If they have an inhaler, help them use it',
                'Keep calm and reassure the person'
            ],
            'severe bleeding': [
                'Call emergency services immediately',
                'Apply direct pressure to wound',
                'Do not remove objects from wound',
                'Keep person lying down',
                'Elevate bleeding area above heart if possible'
            ],
            'unconscious': [
                'Call emergency services immediately',
                'Check breathing and pulse',
                'Place in recovery position if breathing',
                'Start CPR if not breathing',
                'Do not give anything by mouth'
            ],
            'suicide': [
                'Call emergency services or suicide hotline immediately',
                'Do not leave person alone',
                'Remove any dangerous objects',
                'Listen without judgment',
                'Get professional help immediately'
            ]
        }
        
        return instructions.get(keyword, [
            'Call emergency services immediately',
            'Do not leave person alone',
            'Keep person calm and comfortable',
            'Monitor vital signs'
        ])
    
    def get_emergency_contacts(self, country: str = 'India') -> Dict:
        """Get emergency contact numbers by country"""
        
        contacts = {
            'India': {
                'emergency': '112',
                'ambulance': '108',
                'police': '100',
                'fire': '101',
                'suicide_hotline': '91-9152987821'
            },
            'USA': {
                'emergency': '911',
                'suicide_hotline': '988',
                'poison_control': '1-800-222-1222'
            },
            'UK': {
                'emergency': '999 or 112',
                'nhs': '111',
                'suicide_hotline': '116-123'
            },
            'Global': {
                'emergency': '112'
            }
        }
        
        return contacts.get(country, contacts['Global'])

# Singleton instance
emergency_detector = EmergencyDetector()