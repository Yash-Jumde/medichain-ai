from google.cloud import firestore
from datetime import datetime
from typing import Optional, Dict, List, Any
from config.settings import settings
import os
import asyncio

class FirestoreService:
    def __init__(self):
        # Ensure credentials are set
        if settings.google_application_credentials:
            os.environ['GOOGLE_APPLICATION_CREDENTIALS'] = settings.google_application_credentials
        
        self.db = firestore.Client(
            project=settings.google_cloud_project,
            database=settings.firestore_database
        )
    
    def _serialize_doc(self, doc_dict: Dict) -> Dict:
        """Convert Firestore timestamps to ISO strings for JSON serialization"""
        result = {}
        for key, value in doc_dict.items():
            if hasattr(value, 'isoformat'):  # datetime objects
                result[key] = value.isoformat()
            else:
                result[key] = value
        return result
    
    # ===== Patient Management =====
    async def create_patient(self, patient_id: str, data: Dict[str, Any]) -> Dict:
        """Create a new patient record"""
        def _create():
            doc_ref = self.db.collection('patients').document(patient_id)
            patient_data = {
                **data,
                'created_at': firestore.SERVER_TIMESTAMP,
                'updated_at': firestore.SERVER_TIMESTAMP
            }
            doc_ref.set(patient_data)
            # Read back to get actual timestamps
            doc = doc_ref.get()
            if doc.exists:
                result = self._serialize_doc(doc.to_dict())
                result['patient_id'] = patient_id
                return result
            return {'patient_id': patient_id, **data}
        
        return await asyncio.to_thread(_create)
    
    async def get_patient(self, patient_id: str) -> Optional[Dict]:
        """Get patient by ID"""
        def _get():
            doc = self.db.collection('patients').document(patient_id).get()
            if doc.exists:
                result = self._serialize_doc(doc.to_dict())
                result['patient_id'] = doc.id
                return result
            return None
        
        return await asyncio.to_thread(_get)
    
    async def update_patient(self, patient_id: str, data: Dict[str, Any]) -> Dict:
        """Update patient record"""
        def _update():
            doc_ref = self.db.collection('patients').document(patient_id)
            data['updated_at'] = firestore.SERVER_TIMESTAMP
            doc_ref.update(data)
        
        await asyncio.to_thread(_update)
        return await self.get_patient(patient_id)
    
    # ===== Consultation Sessions =====
    async def create_consultation(self, patient_id: str, data: Dict[str, Any]) -> str:
        """Create a new consultation session"""
        def _create():
            doc_ref = self.db.collection('consultations').document()
            consultation_data = {
                'patient_id': patient_id,
                **data,
                'status': 'active',
                'created_at': firestore.SERVER_TIMESTAMP,
                'updated_at': firestore.SERVER_TIMESTAMP
            }
            doc_ref.set(consultation_data)
            return doc_ref.id
        
        return await asyncio.to_thread(_create)
    
    async def get_consultation(self, consultation_id: str) -> Optional[Dict]:
        """Get consultation by ID"""
        def _get():
            doc = self.db.collection('consultations').document(consultation_id).get()
            if doc.exists:
                result = self._serialize_doc(doc.to_dict())
                result['consultation_id'] = doc.id
                return result
            return None
        
        return await asyncio.to_thread(_get)
    
    async def update_consultation(self, consultation_id: str, data: Dict[str, Any]) -> Dict:
        """Update consultation"""
        def _update():
            doc_ref = self.db.collection('consultations').document(consultation_id)
            data['updated_at'] = firestore.SERVER_TIMESTAMP
            doc_ref.update(data)
        
        await asyncio.to_thread(_update)
        return await self.get_consultation(consultation_id)
    
    async def add_conversation_message(self, consultation_id: str, message: Dict[str, Any]):
        """Add a message to consultation conversation"""
        def _add():
            doc_ref = self.db.collection('consultations').document(consultation_id)
            doc_ref.update({
                'conversation': firestore.ArrayUnion([{
                    **message,
                    'timestamp': datetime.now().isoformat()
                }])
            })
        
        await asyncio.to_thread(_add)
    
    # ===== Medical History =====
    async def add_medical_history(self, patient_id: str, entry: Dict[str, Any]) -> str:
        """Add medical history entry"""
        def _add():
            doc_ref = self.db.collection('medical_history').document()
            history_data = {
                'patient_id': patient_id,
                **entry,
                'created_at': firestore.SERVER_TIMESTAMP
            }
            doc_ref.set(history_data)
            return doc_ref.id
        
        return await asyncio.to_thread(_add)
    
    async def get_patient_history(self, patient_id: str) -> List[Dict]:
        """Get all medical history for a patient"""
        def _get():
            # Query without order_by to avoid composite index requirement
            docs = self.db.collection('medical_history')\
                .where('patient_id', '==', patient_id)\
                .stream()
            
            results = []
            for doc in docs:
                data = self._serialize_doc(doc.to_dict())
                data['id'] = doc.id
                results.append(data)
            
            # Sort in memory by created_at (descending)
            # Handle both string timestamps and None values
            results.sort(key=lambda x: x.get('created_at', '') or '', reverse=True)
            return results
        
        return await asyncio.to_thread(_get)
    
    # ===== Diagnoses =====
    async def save_diagnosis(self, consultation_id: str, diagnosis: Dict[str, Any]) -> str:
        """Save diagnosis result"""
        def _save():
            doc_ref = self.db.collection('diagnoses').document()
            diagnosis_data = {
                'consultation_id': consultation_id,
                **diagnosis,
                'created_at': firestore.SERVER_TIMESTAMP
            }
            doc_ref.set(diagnosis_data)
            return doc_ref.id
        
        return await asyncio.to_thread(_save)
    
    # ===== Reminders =====
    async def create_reminder(self, patient_id: str, reminder: Dict[str, Any]) -> str:
        """Create a follow-up reminder"""
        def _create():
            doc_ref = self.db.collection('reminders').document()
            reminder_data = {
                'patient_id': patient_id,
                **reminder,
                'status': 'pending',
                'created_at': firestore.SERVER_TIMESTAMP
            }
            doc_ref.set(reminder_data)
            return doc_ref.id
        
        return await asyncio.to_thread(_create)
    
    async def get_pending_reminders(self) -> List[Dict]:
        """Get all pending reminders"""
        def _get():
            # Query only by status to avoid composite index requirement
            docs = self.db.collection('reminders')\
                .where('status', '==', 'pending')\
                .stream()
            
            results = []
            current_time = datetime.now()
            for doc in docs:
                data = self._serialize_doc(doc.to_dict())
                data['id'] = doc.id
                
                # Filter by scheduled_time in memory
                scheduled_time = data.get('scheduled_time')
                if scheduled_time:
                    # Parse if it's a string
                    if isinstance(scheduled_time, str):
                        try:
                            from dateutil import parser
                            scheduled_time = parser.parse(scheduled_time)
                        except:
                            pass
                    
                    # Only include if scheduled_time is in the past
                    if scheduled_time <= current_time:
                        results.append(data)
                else:
                    results.append(data)
            
            return results
        
        return await asyncio.to_thread(_get)
    
    async def mark_reminder_sent(self, reminder_id: str):
        """Mark reminder as sent"""
        def _update():
            doc_ref = self.db.collection('reminders').document(reminder_id)
            doc_ref.update({
                'status': 'sent',
                'sent_at': firestore.SERVER_TIMESTAMP
            })
        
        await asyncio.to_thread(_update)

# Singleton instance
firestore_service = FirestoreService()