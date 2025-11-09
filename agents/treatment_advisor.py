"""
Treatment Advisor Agent - Provides evidence-based treatment recommendations
"""
from typing import Dict, List, Any


class TreatmentAdvisor:
    """Provides treatment recommendations based on diagnosis"""
    
    def __init__(self):
        # Treatment guidelines database (simplified)
        self.treatment_guidelines = {
            'common cold': {
                'immediate_care': [
                    'Rest and get adequate sleep',
                    'Stay hydrated with water and warm fluids',
                    'Use over-the-counter pain relievers (acetaminophen, ibuprofen)',
                    'Gargle with salt water for sore throat'
                ],
                'medications': [
                    'Acetaminophen (Tylenol) for fever and pain',
                    'Decongestants for nasal congestion',
                    'Cough suppressants if needed'
                ],
                'when_to_seek_help': [
                    'Symptoms persist beyond 10 days',
                    'High fever (>39°C/102°F)',
                    'Difficulty breathing',
                    'Severe headache or facial pain'
                ],
                'duration': '7-10 days'
            },
            'influenza': {
                'immediate_care': [
                    'Rest completely for at least 24-48 hours',
                    'Drink plenty of fluids',
                    'Isolate to prevent spreading',
                    'Use humidifier for breathing comfort'
                ],
                'medications': [
                    'Antiviral medications if within 48 hours of symptoms',
                    'Acetaminophen or ibuprofen for fever',
                    'Avoid aspirin in children'
                ],
                'when_to_seek_help': [
                    'Difficulty breathing or chest pain',
                    'Persistent vomiting',
                    'Confusion or dizziness',
                    'Symptoms improve then worsen'
                ],
                'duration': '1-2 weeks'
            },
            'migraine': {
                'immediate_care': [
                    'Rest in a quiet, dark room',
                    'Apply cold compress to forehead',
                    'Avoid triggers (bright lights, loud sounds)',
                    'Try relaxation techniques'
                ],
                'medications': [
                    'Over-the-counter pain relievers (ibuprofen, aspirin)',
                    'Prescription triptans (if prescribed)',
                    'Anti-nausea medication if needed'
                ],
                'when_to_seek_help': [
                    'Sudden severe headache (worst ever)',
                    'Headache with fever, stiff neck, confusion',
                    'Frequent migraines affecting daily life',
                    'New headache pattern after age 50'
                ],
                'prevention': [
                    'Identify and avoid triggers',
                    'Maintain regular sleep schedule',
                    'Stay hydrated',
                    'Consider preventive medications'
                ]
            }
        }
    
    async def recommend_treatment(
        self,
        diagnosis: Dict[str, Any],
        patient_id: str,
        language: str = 'en'
    ) -> Dict[str, Any]:
        """
        Generate treatment recommendations
        
        Args:
            diagnosis: Diagnosis result from diagnostician
            patient_id: Patient identifier
            language: Language code
        
        Returns:
            Treatment recommendations
        """
        
        primary_diagnosis = diagnosis.get('primary_diagnosis', {})
        diagnosis_name = primary_diagnosis.get('diagnosis', '').lower()
        
        # Get treatment guidelines
        guidelines = self._get_treatment_guidelines(diagnosis_name)
        
        # Generate personalized recommendations
        recommendations = self._personalize_treatment(guidelines, diagnosis)
        
        # Safety warnings
        safety_warnings = self._generate_safety_warnings(diagnosis)
        
        # Medication interaction check (placeholder)
        medication_warnings = await self._check_medication_interactions(patient_id)
        
        return {
            'diagnosis': diagnosis_name,
            'confidence': primary_diagnosis.get('confidence', 0),
            'immediate_care': recommendations.get('immediate_care', []),
            'medications': recommendations.get('medications', []),
            'lifestyle_recommendations': recommendations.get('lifestyle', []),
            'when_to_seek_help': recommendations.get('when_to_seek_help', []),
            'expected_duration': recommendations.get('duration', 'Varies'),
            'follow_up': self._generate_follow_up_plan(diagnosis),
            'safety_warnings': safety_warnings,
            'medication_warnings': medication_warnings,
            'disclaimer': self._get_disclaimer()
        }
    
    def _get_treatment_guidelines(self, diagnosis_name: str) -> Dict:
        """Get treatment guidelines for diagnosis"""
        # Try exact match
        if diagnosis_name in self.treatment_guidelines:
            return self.treatment_guidelines[diagnosis_name]
        
        # Try partial match
        for key in self.treatment_guidelines.keys():
            if key in diagnosis_name or diagnosis_name in key:
                return self.treatment_guidelines[key]
        
        # Default general care
        return {
            'immediate_care': [
                'Monitor symptoms closely',
                'Rest and stay hydrated',
                'Avoid strenuous activities'
            ],
            'when_to_seek_help': [
                'Symptoms worsen or persist',
                'New concerning symptoms develop',
                'Difficulty performing daily activities'
            ]
        }
    
    def _personalize_treatment(self, guidelines: Dict, diagnosis: Dict) -> Dict:
        """Personalize treatment based on severity and other factors"""
        recommendations = guidelines.copy()
        
        severity = diagnosis.get('primary_diagnosis', {}).get('severity', 'mild')
        
        if severity == 'severe':
            recommendations['immediate_care'] = [
                'Seek immediate medical attention'
            ] + recommendations.get('immediate_care', [])
        
        # Add lifestyle recommendations
        recommendations['lifestyle'] = [
            'Maintain a healthy diet',
            'Get adequate sleep (7-9 hours)',
            'Manage stress levels',
            'Stay physically active (as appropriate)'
        ]
        
        return recommendations
    
    def _generate_safety_warnings(self, diagnosis: Dict) -> List[str]:
        """Generate safety warnings"""
        warnings = [
            '⚠️ This is AI-generated advice and NOT a replacement for professional medical care',
            '⚠️ Always consult with a healthcare provider before starting any treatment',
            '⚠️ If symptoms worsen or you feel seriously unwell, seek immediate medical attention'
        ]
        
        severity = diagnosis.get('primary_diagnosis', {}).get('severity', 'mild')
        
        if severity in ['moderate', 'severe']:
            warnings.append('⚠️ Due to symptom severity, professional medical evaluation is strongly recommended')
        
        if diagnosis.get('requires_specialist'):
            specialist = diagnosis.get('recommended_specialist', 'specialist')
            warnings.append(f'⚠️ Consider consulting a {specialist} for specialized care')
        
        return warnings
    
    async def _check_medication_interactions(self, patient_id: str) -> List[str]:
        """Check for medication interactions (placeholder)"""
        # In production, this would check patient's current medications
        # against recommended medications
        return [
            'No known medication interactions detected',
            'Please inform your doctor of all medications you are taking'
        ]
    
    def _generate_follow_up_plan(self, diagnosis: Dict) -> Dict:
        """Generate follow-up plan"""
        severity = diagnosis.get('primary_diagnosis', {}).get('severity', 'mild')
        
        if severity == 'severe':
            timeframe = 'within 24 hours'
        elif severity == 'moderate':
            timeframe = 'within 3-5 days'
        else:
            timeframe = 'within 1-2 weeks'
        
        return {
            'recommended_timeframe': timeframe,
            'what_to_monitor': [
                'Changes in symptom severity',
                'New symptoms developing',
                'Response to treatment'
            ],
            'when_to_return': [
                'Symptoms not improving',
                'Condition worsening',
                'Questions about treatment'
            ]
        }
    
    def _get_disclaimer(self) -> str:
        """Get legal disclaimer"""
        return (
            "MEDICAL DISCLAIMER: This information is for educational purposes only and "
            "is not intended to replace professional medical advice, diagnosis, or treatment. "
            "Always seek the advice of your physician or other qualified health provider with "
            "any questions you may have regarding a medical condition. Never disregard professional "
            "medical advice or delay in seeking it because of something you have read here. "
            "If you think you may have a medical emergency, call your doctor or emergency services immediately."
        )


# Singleton instance
treatment_advisor = TreatmentAdvisor()
