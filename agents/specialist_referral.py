"""
Specialist Referral Agent - Finds nearby specialists based on diagnosis
"""
from typing import Dict, List, Any
import asyncio
from services.maps_service import maps_service


class SpecialistReferral:
    """Finds and recommends specialists based on diagnosis"""
    
    def __init__(self):
        pass
    
    async def find_specialists(
        self,
        diagnosis: Dict[str, Any],
        location: str = None,
        latitude: float = None,
        longitude: float = None,
        language: str = 'en'
    ) -> Dict[str, Any]:
        """
        Find specialists based on diagnosis
        
        Args:
            diagnosis: Diagnosis result
            location: Location string
            latitude: Latitude coordinate
            longitude: Longitude coordinate
            language: Language code
        
        Returns:
            Specialist recommendations with locations
        """
        
        # Determine specialist type needed
        specialist_type = diagnosis.get('recommended_specialist', 'general_physician')
        primary_diagnosis = diagnosis.get('primary_diagnosis', {})
        
        # If no location provided, return general recommendation
        if not location and not (latitude and longitude):
            return {
                'specialist_type': specialist_type,
                'recommendation': f"Based on your diagnosis, consultation with a {specialist_type} is recommended.",
                'diagnosis': primary_diagnosis.get('diagnosis'),
                'urgency': self._determine_urgency(diagnosis),
                'next_steps': [
                    f"Search for a qualified {specialist_type} in your area",
                    "Check if your insurance covers specialist visits",
                    "Prepare list of symptoms and current medications",
                    "Bring any relevant medical records"
                ],
                'location_required': True
            }
        
        # Find nearby specialists using Maps service
        try:
            # Run the blocking maps service call in a thread pool
            doctors = await asyncio.to_thread(
                self._find_doctors_sync,
                specialist_type,
                location,
                latitude,
                longitude
            )
            
            return {
                'specialist_type': specialist_type,
                'diagnosis': primary_diagnosis.get('diagnosis'),
                'urgency': self._determine_urgency(diagnosis),
                'specialists_found': len(doctors),
                'specialists': doctors[:5],  # Top 5 results
                'next_steps': [
                    "Review the specialist options below",
                    "Call ahead to verify insurance acceptance",
                    "Schedule an appointment soon",
                    "Prepare your medical history and symptom timeline"
                ],
                'search_params': {
                    'specialty': specialist_type,
                    'location': location or f"{latitude}, {longitude}",
                    'radius': '5km'
                }
            }
        
        except Exception as e:
            print(f"Error finding specialists: {e}")
            return {
                'specialist_type': specialist_type,
                'diagnosis': primary_diagnosis.get('diagnosis'),
                'error': str(e),
                'recommendation': f"Please search for a {specialist_type} in your area manually.",
                'next_steps': [
                    f"Search online for '{specialist_type} near me'",
                    "Ask your primary care doctor for referral",
                    "Check your insurance provider directory"
                ]
            }
    
    def _find_doctors_sync(
        self,
        specialty: str,
        location: str = None,
        latitude: float = None,
        longitude: float = None
    ) -> List[Dict]:
        """Synchronous wrapper for maps service (to be run in thread pool)"""
        # Note: maps_service methods are declared async but call sync code
        # We need to create an event loop or call the underlying sync methods
        import asyncio
        
        try:
            # Create new event loop for this thread
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)
            
            result = loop.run_until_complete(
                maps_service.find_nearby_doctors(
                    specialty=specialty,
                    location=location,
                    latitude=latitude,
                    longitude=longitude,
                    radius=5000,
                    max_results=10
                )
            )
            
            loop.close()
            return result
        except Exception as e:
            print(f"Error in _find_doctors_sync: {e}")
            return []
    
    def _determine_urgency(self, diagnosis: Dict) -> str:
        """Determine urgency level for specialist consultation"""
        severity = diagnosis.get('primary_diagnosis', {}).get('severity', 'mild')
        confidence = diagnosis.get('primary_diagnosis', {}).get('confidence', 0)
        
        if severity == 'severe' or confidence > 0.8:
            return 'urgent'
        elif severity == 'moderate':
            return 'soon'
        else:
            return 'routine'
    
    def format_specialist_info(self, specialist: Dict) -> str:
        """Format specialist information for display"""
        lines = [
            f"**{specialist.get('name')}**",
            f"Address: {specialist.get('address')}",
        ]
        
        if specialist.get('phone'):
            lines.append(f"Phone: {specialist.get('phone')}")
        
        if specialist.get('rating'):
            lines.append(f"Rating: {specialist.get('rating')}⭐ ({specialist.get('user_ratings_total', 0)} reviews)")
        
        if specialist.get('is_open') is not None:
            status = "🟢 Open now" if specialist.get('is_open') else "🔴 Closed"
            lines.append(status)
        
        return '\n'.join(lines)


# Singleton instance
specialist_referral = SpecialistReferral()
