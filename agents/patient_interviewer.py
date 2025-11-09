"""
Patient Interviewer Agent - Empathetic symptom collection through conversation
"""
from typing import Dict, List, Any
import re
import os
from google import genai
from google.genai import types
from config.settings import settings


class PatientInterviewer:
    """Conducts empathetic patient interviews to collect symptoms"""
    
    def __init__(self):
        # Initialize Gemini client with API key from settings
        try:
            api_key = settings.gemini_api_key
            if not api_key:
                raise ValueError("GEMINI_API_KEY not found in settings")
            
            self.client = genai.Client(api_key=api_key)
            self.model_id = "gemini-2.0-flash-exp"
            self.use_ai = True
            print(f"✓ Patient Interviewer initialized with AI")
        except Exception as e:
            print(f"⚠ Warning: Could not initialize Gemini AI: {e}")
            print(f"⚠ Falling back to keyword-based interviewing")
            self.client = None
            self.use_ai = False
        
        self.symptom_keywords = [
            'pain', 'ache', 'fever', 'cough', 'headache', 'nausea',
            'dizzy', 'tired', 'weak', 'bleeding', 'swelling', 'rash',
            'breathing', 'chest', 'stomach', 'back', 'joint'
        ]
        
        self.follow_up_questions = {
            'pain': [
                "Where exactly is the pain located?",
                "On a scale of 1-10, how severe is the pain?",
                "When did the pain start?",
                "Is it constant or does it come and go?"
            ],
            'fever': [
                "Do you know your temperature?",
                "How long have you had the fever?",
                "Are you experiencing chills or sweating?"
            ],
            'cough': [
                "Is it a dry cough or are you producing mucus?",
                "How long have you had the cough?",
                "Is there any blood in the mucus?"
            ],
            'breathing': [
                "Are you having difficulty breathing at rest or during activity?",
                "Do you have any chest pain with breathing?",
                "Have you experienced wheezing?"
            ]
        }
    
    async def interview(self, message: str, conversation_history: str = "", language: str = 'en') -> Dict[str, Any]:
        """
        Conduct patient interview using AI
        
        Args:
            message: Patient's current message
            conversation_history: Previous conversation as text
            language: Language code
        
        Returns:
            Interview result with symptoms and follow-up questions
        """
        
        # If AI is not available, use fallback immediately
        if not self.use_ai or not self.client:
            return self._fallback_interview(message, conversation_history, language)
        
        # Build prompt for Gemini
        prompt = f"""You are a medical patient interviewer. Analyze the conversation and determine if you have enough information to proceed with diagnosis.

Conversation so far:
{conversation_history}

Patient's latest message: {message}

Your task:
1. Extract all symptoms mentioned in the ENTIRE conversation
2. Determine if you have enough information (symptom type, duration, severity, related symptoms)
3. If information is sufficient, return "COMPLETE"
4. If more information is needed, ask ONLY the questions that haven't been answered yet

Required information for completeness:
- What symptoms are present
- How long symptoms have lasted
- Severity of symptoms
- Any related or accompanying symptoms

IMPORTANT: Do NOT repeat questions that have already been answered in the conversation history!

Respond in JSON format:
{{
    "complete": true/false,
    "symptoms": ["symptom1", "symptom2"],
    "missing_info": ["what info is still needed"],
    "response": "Your empathetic response to the patient (ask new questions if not complete)"
}}"""

        try:
            response = self.client.models.generate_content(
                model=self.model_id,
                contents=prompt,
                config=types.GenerateContentConfig(
                    temperature=0.3,
                    response_mime_type="application/json"
                )
            )
            
            import json
            result = json.loads(response.text)
            
            return {
                'complete': result.get('complete', False),
                'symptoms': [{'symptom': s, 'context': ''} for s in result.get('symptoms', [])],
                'questions': result.get('missing_info', []),
                'response': result.get('response', 'Thank you for sharing. Could you tell me more?'),
                'confidence': 0.9 if result.get('complete') else 0.5
            }
            
        except Exception as e:
            print(f"Error in AI interview: {e}")
            # Fallback to simple logic
            return self._fallback_interview(message, conversation_history, language)
    
    def _fallback_interview(self, message: str, conversation_history: str, language: str) -> Dict[str, Any]:
        """Fallback interview logic when AI fails"""
        full_context = conversation_history + "\n" + message if conversation_history else message
        
        # Extract symptoms from full context
        symptoms = self._extract_symptoms(full_context)
        
        # Check if we have enough information from the full conversation
        has_duration = any(word in full_context.lower() for word in ['days', 'weeks', 'hours', 'for', 'since'])
        has_type = any(word in full_context.lower() for word in ['dry', 'wet', 'productive', 'severe', 'mild', 'sharp', 'dull'])
        
        # Be more lenient - if they mentioned duration and type, that's enough
        is_complete = len(symptoms) > 0 and has_duration and has_type
        
        if is_complete:
            response = "Thank you for providing that information. Let me analyze your symptoms and provide a diagnosis."
        else:
            questions = []
            if not has_duration:
                questions.append("How long have you had these symptoms?")
            if not has_type:
                questions.append("Can you describe the symptoms in more detail?")
            
            response = f"Thank you for sharing. To help you better, I need a bit more information:\n" + "\n".join(f"- {q}" for q in questions)
        
        return {
            'complete': is_complete,
            'symptoms': symptoms,
            'questions': [],
            'response': response,
            'confidence': 0.7 if is_complete else 0.4
        }
    
    def _extract_symptoms(self, message: str) -> List[Dict[str, str]]:
        """Extract symptoms from patient message"""
        message_lower = message.lower()
        symptoms = []
        
        for keyword in self.symptom_keywords:
            if keyword in message_lower:
                # Extract context around the symptom
                context = self._extract_context(message, keyword)
                symptoms.append({
                    'symptom': keyword,
                    'context': context,
                    'mentioned': True
                })
        
        return symptoms
    
    def _extract_context(self, message: str, keyword: str) -> str:
        """Extract context around a keyword"""
        # Find the sentence containing the keyword
        sentences = message.split('.')
        for sentence in sentences:
            if keyword in sentence.lower():
                return sentence.strip()
        return ""
    
    def _generate_follow_up_questions(self, symptoms: List[Dict], message: str) -> List[str]:
        """Generate relevant follow-up questions"""
        questions = []
        
        # General questions if no symptoms detected
        if not symptoms:
            return [
                "Can you describe your main concern or symptom?",
                "When did you first notice these symptoms?",
                "Have you experienced anything like this before?"
            ]
        
        # Specific questions based on symptoms
        for symptom in symptoms[:2]:  # Limit to avoid overwhelming
            symptom_name = symptom['symptom']
            if symptom_name in self.follow_up_questions:
                relevant_questions = self.follow_up_questions[symptom_name]
                # Add questions not already answered
                for q in relevant_questions[:2]:
                    questions.append(q)
        
        # Add general questions
        if 'how long' not in message.lower():
            questions.append("How long have you been experiencing these symptoms?")
        
        if 'medication' not in message.lower():
            questions.append("Are you currently taking any medications?")
        
        return questions[:4]  # Limit to 4 questions
    
    def _generate_response(self, symptoms: List[Dict], is_complete: bool, 
                          questions: List[str], language: str) -> str:
        """Generate empathetic response"""
        
        if not symptoms:
            return (
                "I understand you're not feeling well. To help you better, "
                "could you please describe your symptoms in more detail?"
            )
        
        symptom_summary = ', '.join([s['symptom'] for s in symptoms])
        
        if is_complete:
            return (
                f"Thank you for sharing that information. I understand you're experiencing "
                f"{symptom_summary}. I have enough details to proceed with an analysis. "
                f"Let me consult medical resources to provide you with the best guidance."
            )
        else:
            questions_text = '\n- '.join([''] + questions)
            return (
                f"I understand you're experiencing {symptom_summary}. "
                f"To provide you with the most accurate guidance, I'd like to ask a few more questions:"
                f"{questions_text}"
            )


# Singleton instance
patient_interviewer = PatientInterviewer()
