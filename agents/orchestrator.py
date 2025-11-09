"""
Orchestrator Agent - Coordinates the multi-agent medical consultation workflow
"""
from typing import Dict, Any, Optional
import uuid
from datetime import datetime

from services.firestore_service import firestore_service
from services.emergency_detector import emergency_detector
from agents.patient_interviewer import patient_interviewer
from agents.medical_researcher import medical_researcher
from agents.diagnostician import diagnostician
from agents.treatment_advisor import treatment_advisor
from agents.specialist_referral import specialist_referral


class Orchestrator:
    """Coordinates the consultation flow between different medical agents"""
    
    def __init__(self):
        self.workflow_stages = [
            'emergency_check',
            'interview',
            'research',
            'diagnosis',
            'treatment',
            'referral'
        ]
    
    async def run_consultation(
        self,
        patient_id: str,
        user_message: str,
        consultation_id: Optional[str] = None,
        language: str = 'en'
    ) -> Dict[str, Any]:
        """
        Run a complete medical consultation workflow
        
        Args:
            patient_id: Patient identifier
            user_message: Patient's message/symptoms
            consultation_id: Existing consultation ID (if continuing)
            language: Language code for responses
        
        Returns:
            Consultation result with diagnosis, treatment, and referrals
        """
        
        # Step 1: Emergency Detection
        is_emergency, severity, emergency_details = emergency_detector.detect_emergency(user_message)
        
        if is_emergency and severity == 'critical':
            # Critical emergency - return immediately with conversation
            return {
                'status': 'emergency',
                'severity': severity,
                'emergency_info': emergency_details,
                'message': 'CRITICAL EMERGENCY DETECTED - CALL EMERGENCY SERVICES IMMEDIATELY',
                'skip_consultation': True,
                'conversation': [
                    {
                        'role': 'user',
                        'content': user_message,
                        'timestamp': datetime.now().isoformat()
                    },
                    {
                        'role': 'assistant',
                        'content': 'CRITICAL EMERGENCY DETECTED! Please call emergency services immediately.',
                        'timestamp': datetime.now().isoformat()
                    }
                ]
            }
        
        # Step 2: Create or get consultation
        if not consultation_id:
            consultation_id = await firestore_service.create_consultation(
                patient_id=patient_id,
                data={
                    'language': language,
                    'initial_message': user_message,
                    'stage': 'interview'
                }
            )
            conversation_history = ""
        else:
            # Get existing consultation and conversation history
            consultation = await firestore_service.get_consultation(consultation_id)
            conversation_history_list = consultation.get('conversation', []) if consultation else []
            
            # Build conversation context for the interviewer
            conversation_history = "\n".join([
                f"{msg['role']}: {msg['content']}" 
                for msg in conversation_history_list
            ])
        
        # Step 3: Patient Interview with conversation context
        interview_result = await patient_interviewer.interview(
            message=user_message,
            conversation_history=conversation_history,
            language=language
        )
        
        # Add conversation to consultation
        await firestore_service.add_conversation_message(
            consultation_id,
            {
                'role': 'patient',
                'content': user_message
            }
        )
        
        await firestore_service.add_conversation_message(
            consultation_id,
            {
                'role': 'interviewer',
                'content': interview_result['response']
            }
        )
        
        # Check if we need more information
        if not interview_result.get('complete', False):
            # Get conversation history
            consultation = await firestore_service.get_consultation(consultation_id)
            conversation = consultation.get('conversation', []) if consultation else []
            
            return {
                'consultation_id': consultation_id,
                'status': 'gathering_info',
                'stage': 'interview',
                'response': interview_result['response'],
                'questions': interview_result.get('questions', []),
                'symptoms_collected': interview_result.get('symptoms', []),
                'conversation': conversation
            }
        
        # Step 4: Medical Research (if needed)
        symptoms = interview_result.get('symptoms', [])
        research_result = await medical_researcher.research(symptoms, language)
        
        # Step 5: Diagnosis
        diagnosis_result = await diagnostician.diagnose(
            symptoms=symptoms,
            medical_history=await self._get_patient_history(patient_id),
            research_context=research_result
        )
        
        # Save diagnosis
        diagnosis_id = await firestore_service.save_diagnosis(
            consultation_id,
            diagnosis_result
        )
        
        # Step 6: Treatment Recommendations
        treatment_result = await treatment_advisor.recommend_treatment(
            diagnosis=diagnosis_result,
            patient_id=patient_id,
            language=language
        )
        
        # Step 7: Specialist Referral (if needed)
        referral_result = None
        if diagnosis_result.get('requires_specialist', False):
            # Get patient info for location
            patient_data = await firestore_service.get_patient(patient_id)
            
            referral_result = await specialist_referral.find_specialists(
                diagnosis=diagnosis_result,
                location=patient_data.get('location') if patient_data else None,
                language=language
            )
        
        # Update consultation with complete results
        await firestore_service.update_consultation(
            consultation_id,
            {
                'stage': 'complete',
                'status': 'completed',
                'diagnosis_id': diagnosis_id,
                'symptoms': symptoms,
                'diagnosis': diagnosis_result,
                'treatment': treatment_result,
                'specialist_referral': referral_result,
                'completed_at': datetime.now().isoformat()
            }
        )
        
        # Save to medical history
        try:
            # Extract medication names if they're in dict format
            medications_list = []
            if treatment_result and treatment_result.get('medications'):
                for med in treatment_result['medications']:
                    if isinstance(med, dict):
                        # If it's a dict, try to get the name field
                        medications_list.append(med.get('name', med.get('medication', str(med))))
                    else:
                        # If it's already a string, use it directly
                        medications_list.append(str(med))
            
            # Extract symptom names if they're in dict format
            symptoms_text = ""
            if symptoms:
                symptom_names = []
                for symptom in symptoms[:3]:  # Take first 3 symptoms
                    if isinstance(symptom, dict):
                        symptom_names.append(symptom.get('symptom', symptom.get('name', str(symptom))))
                    else:
                        symptom_names.append(str(symptom))
                symptoms_text = f"Symptoms: {', '.join(symptom_names)}..."
            else:
                symptoms_text = diagnosis_result.get('explanation', '')
            
            history_entry = {
                'consultation_id': consultation_id,
                'condition': diagnosis_result.get('primary_diagnosis', 'Medical Consultation'),
                'diagnosed_date': datetime.now().strftime('%Y-%m-%d'),
                'medications': medications_list,
                'notes': symptoms_text,
                'diagnosis': diagnosis_result.get('primary_diagnosis', ''),
                'treatment': treatment_result.get('recommendations', '') if treatment_result else ''
            }
            await firestore_service.add_medical_history(patient_id, history_entry)
        except Exception as e:
            print(f"Error saving to medical history: {e}")
            import traceback
            traceback.print_exc()
        
        # Get conversation history
        consultation = await firestore_service.get_consultation(consultation_id)
        conversation = consultation.get('conversation', []) if consultation else []
        
        # Compile final result
        result = {
            'consultation_id': consultation_id,
            'status': 'completed',
            'emergency_alert': emergency_details if is_emergency else None,
            'symptoms': symptoms,
            'diagnosis': diagnosis_result,
            'treatment': treatment_result,
            'specialist_referral': referral_result,
            'conversation': conversation,
            'language': language
        }
        
        return result
    
    async def _get_patient_history(self, patient_id: str) -> Dict[str, Any]:
        """Get patient's medical history"""
        try:
            history = await firestore_service.get_patient_history(patient_id)
            return {
                'has_history': len(history) > 0,
                'entries': history
            }
        except Exception as e:
            print(f"Error fetching patient history: {e}")
            return {
                'has_history': False,
                'entries': []
            }


# Singleton instance
orchestrator = Orchestrator()
