"""
Diagnostician Agent - Performs differential diagnosis with confidence scores
"""
from typing import Dict, List, Any
import re
from google import genai
from google.genai import types
from config.settings import settings


class Diagnostician:
    """Performs medical diagnosis based on symptoms and medical history"""
    
    def __init__(self):
        # Initialize Gemini client
        try:
            api_key = settings.gemini_api_key
            if not api_key:
                raise ValueError("GEMINI_API_KEY not found in settings")
            
            self.client = genai.Client(api_key=api_key)
            self.model_id = "gemini-2.0-flash-exp"
            self.use_ai = True
            print(f"✓ Diagnostician initialized with AI")
        except Exception as e:
            print(f"⚠ Warning: Could not initialize Gemini AI for Diagnostician: {e}")
            print(f"⚠ Falling back to pattern-based diagnosis")
            self.client = None
            self.use_ai = False
        
        # Simplified diagnostic knowledge base (fallback only)
        self.diagnosis_patterns = {
            'common_cold': {
                'symptoms': ['cough', 'fever', 'headache', 'tired'],
                'severity': 'mild',
                'requires_specialist': False
            },
            'influenza': {
                'symptoms': ['fever', 'cough', 'ache', 'tired', 'headache'],
                'severity': 'moderate',
                'requires_specialist': False
            },
            'migraine': {
                'symptoms': ['headache', 'nausea', 'dizzy'],
                'severity': 'moderate',
                'requires_specialist': True,
                'specialist': 'neurologist'
            },
            'gastritis': {
                'symptoms': ['stomach', 'nausea', 'pain'],
                'severity': 'moderate',
                'requires_specialist': False
            },
            'hypertension': {
                'symptoms': ['headache', 'dizzy', 'chest'],
                'severity': 'moderate',
                'requires_specialist': True,
                'specialist': 'cardiologist'
            },
            'respiratory_infection': {
                'symptoms': ['cough', 'breathing', 'fever', 'chest'],
                'severity': 'moderate',
                'requires_specialist': True,
                'specialist': 'pulmonologist'
            },
            'arthritis': {
                'symptoms': ['joint', 'pain', 'swelling'],
                'severity': 'moderate',
                'requires_specialist': True,
                'specialist': 'orthopedic'
            },
            'dermatitis': {
                'symptoms': ['rash', 'skin', 'swelling'],
                'severity': 'mild',
                'requires_specialist': True,
                'specialist': 'dermatologist'
            }
        }
    
    async def diagnose(
        self,
        symptoms: List[Dict[str, Any]],
        medical_history: Dict[str, Any],
        research_context: Dict[str, Any] = None
    ) -> Dict[str, Any]:
        """
        Perform differential diagnosis
        
        Args:
            symptoms: List of patient symptoms
            medical_history: Patient's medical history
            research_context: Additional research context
        
        Returns:
            Diagnosis with confidence scores and recommendations
        """
        
        # If AI is available, use it
        if self.use_ai and self.client:
            try:
                return await self._diagnose_with_ai(symptoms, medical_history, research_context)
            except Exception as e:
                print(f"⚠ AI diagnosis failed, falling back to pattern matching: {e}")
                # Fall through to pattern-based diagnosis
        
        # Fallback: Pattern-based diagnosis
        return self._diagnose_with_patterns(symptoms, medical_history, research_context)
    
    async def _diagnose_with_ai(
        self,
        symptoms: List[Dict[str, Any]],
        medical_history: Dict[str, Any],
        research_context: Dict[str, Any] = None
    ) -> Dict[str, Any]:
        """Use Gemini AI to perform intelligent diagnosis"""
        
        # Build comprehensive context
        symptom_text = "\n".join([
            f"- {s['symptom']} (severity: {s.get('severity', 'unknown')}, duration: {s.get('duration', 'unknown')})"
            for s in symptoms
        ])
        
        history_text = ""
        if medical_history:
            if medical_history.get('conditions'):
                history_text += f"\nExisting Conditions: {', '.join(medical_history['conditions'])}"
            if medical_history.get('medications'):
                history_text += f"\nCurrent Medications: {', '.join(medical_history['medications'])}"
            if medical_history.get('allergies'):
                history_text += f"\nAllergies: {', '.join(medical_history['allergies'])}"
        
        research_text = ""
        if research_context:
            research_text = f"\n\nAdditional Research Context:\n{research_context}"
        
        prompt = f"""You are an expert medical diagnostician. Based on the patient information below, provide a comprehensive differential diagnosis.

PATIENT SYMPTOMS:
{symptom_text}

MEDICAL HISTORY:{history_text}{research_text}

Provide your diagnosis in EXACTLY this JSON format:
{{
    "primary_diagnosis": {{
        "diagnosis": "Most likely condition name",
        "confidence": 0.XX (0.0-1.0),
        "severity": "mild/moderate/severe/critical",
        "requires_specialist": true/false,
        "specialist_type": "type of specialist needed or general_physician",
        "reasoning": "Brief explanation why this is the primary diagnosis"
    }},
    "differential_diagnoses": [
        {{
            "diagnosis": "Alternative condition 1",
            "confidence": 0.XX,
            "severity": "mild/moderate/severe/critical",
            "requires_specialist": true/false,
            "specialist_type": "specialist type",
            "reasoning": "Why this is considered"
        }},
        {{
            "diagnosis": "Alternative condition 2",
            "confidence": 0.XX,
            "severity": "mild/moderate/severe/critical",
            "requires_specialist": true/false,
            "specialist_type": "specialist type",
            "reasoning": "Why this is considered"
        }}
    ],
    "red_flags": ["Any concerning symptoms requiring immediate attention"],
    "clinical_notes": "Important considerations for this case"
}}

IMPORTANT:
- For traumatic injuries (falls, crashes, impacts), focus on musculoskeletal and traumatic diagnoses
- For bleeding/wounds, consider lacerations, fractures, internal injuries
- Match severity to the mechanism of injury (bike crash = likely severe trauma)
- Confidence should reflect diagnostic certainty (0.7-0.9 for clear cases)
- Provide 2-3 differential diagnoses
- Be specific about specialist needs
- Consider mechanism of injury in your diagnosis

Return ONLY valid JSON, no additional text."""

        # Call Gemini AI
        response = self.client.models.generate_content(
            model=self.model_id,
            contents=prompt,
            config=types.GenerateContentConfig(
                temperature=0.3,  # Lower temperature for more consistent medical diagnoses
                top_p=0.8,
                max_output_tokens=2000,
            )
        )
        
        # Extract and parse JSON response
        response_text = response.text.strip()
        
        # Remove markdown code blocks if present
        if response_text.startswith("```"):
            response_text = response_text.split("```")[1]
            if response_text.startswith("json"):
                response_text = response_text[4:]
            response_text = response_text.strip()
        
        import json
        diagnosis_data = json.loads(response_text)
        
        # Add confidence level and format
        primary = diagnosis_data['primary_diagnosis']
        confidence = primary['confidence']
        
        return {
            'primary_diagnosis': primary,
            'differential_diagnoses': diagnosis_data.get('differential_diagnoses', []),
            'confidence_level': self._get_confidence_level(confidence),
            'symptoms_analyzed': [s['symptom'] for s in symptoms],
            'requires_specialist': primary['requires_specialist'],
            'recommended_specialist': primary['specialist_type'],
            'severity': primary['severity'],
            'red_flags': diagnosis_data.get('red_flags', []),
            'notes': diagnosis_data.get('clinical_notes', '')
        }
    
    def _diagnose_with_patterns(
        self,
        symptoms: List[Dict[str, Any]],
        medical_history: Dict[str, Any],
        research_context: Dict[str, Any] = None
    ) -> Dict[str, Any]:
        """Fallback pattern-based diagnosis"""
    def _diagnose_with_patterns(
        self,
        symptoms: List[Dict[str, Any]],
        medical_history: Dict[str, Any],
        research_context: Dict[str, Any] = None
    ) -> Dict[str, Any]:
        """Fallback pattern-based diagnosis"""
        
        # Extract symptom keywords
        symptom_keywords = [s['symptom'].lower() for s in symptoms]
        
        # Calculate matches for each possible diagnosis
        diagnosis_scores = []
        
        for diagnosis_name, diagnosis_info in self.diagnosis_patterns.items():
            score = self._calculate_match_score(symptom_keywords, diagnosis_info['symptoms'])
            
            if score > 0:
                diagnosis_scores.append({
                    'diagnosis': diagnosis_name.replace('_', ' ').title(),
                    'confidence': score,
                    'severity': diagnosis_info['severity'],
                    'requires_specialist': diagnosis_info.get('requires_specialist', False),
                    'specialist_type': diagnosis_info.get('specialist', 'general_physician'),
                    'matching_symptoms': self._get_matching_symptoms(
                        symptom_keywords, 
                        diagnosis_info['symptoms']
                    )
                })
        
        # Sort by confidence
        diagnosis_scores.sort(key=lambda x: x['confidence'], reverse=True)
        
        # Get top diagnosis
        primary_diagnosis = diagnosis_scores[0] if diagnosis_scores else {
            'diagnosis': 'General Malaise',
            'confidence': 0.3,
            'severity': 'mild',
            'requires_specialist': False,
            'specialist_type': 'general_physician',
            'matching_symptoms': symptom_keywords
        }
        
        # Differential diagnoses (top 3)
        differential = diagnosis_scores[1:4] if len(diagnosis_scores) > 1 else []
        
        return {
            'primary_diagnosis': primary_diagnosis,
            'differential_diagnoses': differential,
            'confidence_level': self._get_confidence_level(primary_diagnosis['confidence']),
            'symptoms_analyzed': symptom_keywords,
            'requires_specialist': primary_diagnosis['requires_specialist'],
            'recommended_specialist': primary_diagnosis['specialist_type'],
            'severity': primary_diagnosis['severity'],
            'notes': self._generate_diagnostic_notes(primary_diagnosis, medical_history)
        }
    
    def _calculate_match_score(self, patient_symptoms: List[str], 
                               diagnosis_symptoms: List[str]) -> float:
        """Calculate how well symptoms match a diagnosis"""
        if not patient_symptoms or not diagnosis_symptoms:
            return 0.0
        
        matches = 0
        for psymptom in patient_symptoms:
            for dsymptom in diagnosis_symptoms:
                if psymptom in dsymptom or dsymptom in psymptom:
                    matches += 1
                    break
        
        # Score is percentage of diagnosis symptoms that match
        score = matches / len(diagnosis_symptoms)
        
        # Bonus if patient has more matching symptoms
        if matches > len(diagnosis_symptoms) / 2:
            score += 0.1
        
        return min(score, 1.0)
    
    def _get_matching_symptoms(self, patient_symptoms: List[str], 
                               diagnosis_symptoms: List[str]) -> List[str]:
        """Get list of matching symptoms"""
        matches = []
        for psymptom in patient_symptoms:
            for dsymptom in diagnosis_symptoms:
                if psymptom in dsymptom or dsymptom in psymptom:
                    matches.append(psymptom)
                    break
        return matches
    
    def _get_confidence_level(self, score: float) -> str:
        """Convert score to confidence level"""
        if score >= 0.8:
            return 'high'
        elif score >= 0.5:
            return 'moderate'
        else:
            return 'low'
    
    def _generate_diagnostic_notes(self, diagnosis: Dict, medical_history: Dict) -> str:
        """Generate diagnostic notes"""
        notes = f"Based on symptom analysis, {diagnosis['diagnosis']} appears most likely "
        notes += f"with {diagnosis['confidence']:.0%} confidence. "
        
        if diagnosis['requires_specialist']:
            notes += f"Recommend consultation with {diagnosis['specialist_type']}. "
        
        if medical_history.get('has_history'):
            notes += "Patient medical history has been considered in this assessment."
        
        return notes


# Singleton instance
diagnostician = Diagnostician()
