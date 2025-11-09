import googlemaps
from typing import List, Dict, Optional, Tuple
from config.settings import settings

class MapsService:
    """Google Maps integration for finding nearby doctors and specialists"""
    
    def __init__(self):
        try:
            if not settings.google_maps_api_key:
                print(" Warning: GOOGLE_MAPS_API_KEY not configured. Doctor finder will be disabled.")
                self.client = None
            else:
                self.client = googlemaps.Client(key=settings.google_maps_api_key)
                print(" Google Maps API initialized")
        except Exception as e:
            print(f"⚠ Warning: Could not initialize Google Maps: {e}")
            self.client = None
        
        # Specialty mappings to search terms
        self.specialty_keywords = {
            'cardiologist': ['cardiologist', 'heart doctor', 'cardiac specialist'],
            'dermatologist': ['dermatologist', 'skin doctor'],
            'neurologist': ['neurologist', 'brain doctor', 'nerve specialist'],
            'orthopedic': ['orthopedic surgeon', 'bone doctor', 'orthopedist'],
            'pediatrician': ['pediatrician', 'children doctor', 'child specialist'],
            'psychiatrist': ['psychiatrist', 'mental health doctor'],
            'general_physician': ['general physician', 'family doctor', 'GP'],
            'gastroenterologist': ['gastroenterologist', 'stomach doctor'],
            'pulmonologist': ['pulmonologist', 'lung doctor', 'respiratory specialist'],
            'endocrinologist': ['endocrinologist', 'diabetes doctor', 'hormone specialist'],
            'ophthalmologist': ['ophthalmologist', 'eye doctor'],
            'ent': ['ENT specialist', 'ear nose throat doctor'],
            'urologist': ['urologist', 'kidney doctor'],
            'gynecologist': ['gynecologist', 'women health doctor']
        }
    
    async def find_nearby_doctors(
        self,
        specialty: str,
        location: Optional[str] = None,
        latitude: Optional[float] = None,
        longitude: Optional[float] = None,
        radius: int = 5000,
        max_results: int = 10
    ) -> List[Dict]:
        """
        Find nearby doctors based on specialty and location
        
        Args:
            specialty: Medical specialty (e.g., 'cardiologist')
            location: Address or place name
            latitude: Location latitude (if known)
            longitude: Location longitude (if known)
            radius: Search radius in meters (default 5km)
            max_results: Maximum number of results
        
        Returns:
            List of doctor/clinic information
        """
        
        # Check if Maps API is available
        if not self.client:
            print("⚠ Google Maps API not available - returning empty list")
            return []
        
        try:
            # Determine location
            if latitude and longitude:
                search_location = (latitude, longitude)
            elif location:
                # Geocode the location (synchronous call)
                geocode_result = self.client.geocode(location)
                if not geocode_result:
                    print(f"Could not geocode location: {location}")
                    return []
                search_location = geocode_result[0]['geometry']['location']
                search_location = (search_location['lat'], search_location['lng'])
            else:
                print("No location or coordinates provided")
                return []
            
            # Get search keywords for specialty
            search_terms = self.specialty_keywords.get(
                specialty.lower().replace(' ', '_'),
                [specialty]
            )
            
            all_results = []
            
            # Search for each keyword
            for keyword in search_terms[:2]:  # Limit to first 2 keywords to avoid rate limits
                query = f"{keyword} doctor clinic hospital"
                
                try:
                    places_result = self.client.places_nearby(
                        location=search_location,
                        radius=radius,
                        keyword=query,
                        type='doctor'
                    )
                    
                    if places_result.get('results'):
                        all_results.extend(places_result['results'])
                
                except Exception as e:
                    print(f"Error searching for {keyword}: {str(e)}")
                    continue
            
            # Remove duplicates and format results
            seen_ids = set()
            formatted_results = []
            
            for place in all_results:
                place_id = place.get('place_id')
                if place_id in seen_ids:
                    continue
                seen_ids.add(place_id)
                
                formatted_place = self._format_place_result(place)
                formatted_results.append(formatted_place)
                
                if len(formatted_results) >= max_results:
                    break
            
            # Sort by rating and distance
            formatted_results.sort(
                key=lambda x: (
                    -(x.get('rating', 0) or 0),
                    x.get('distance', float('inf'))
                )
            )
            
            return formatted_results[:max_results]
        
        except Exception as e:
            print(f"Error in find_nearby_doctors: {str(e)}")
            import traceback
            traceback.print_exc()
            return []
    
    def _format_place_result(self, place: Dict) -> Dict:
        """Format Google Places result into standardized format"""
        
        location = place.get('geometry', {}).get('location', {})
        
        return {
            'place_id': place.get('place_id'),
            'name': place.get('name'),
            'address': place.get('vicinity'),
            'full_address': place.get('formatted_address'),
            'latitude': location.get('lat'),
            'longitude': location.get('lng'),
            'rating': place.get('rating'),
            'user_ratings_total': place.get('user_ratings_total'),
            'is_open': place.get('opening_hours', {}).get('open_now'),
            'phone': None,  # Need to call place details for phone
            'website': None,  # Need to call place details for website
            'types': place.get('types', []),
            'distance': None  # Will be calculated if needed
        }
    
    async def get_place_details(self, place_id: str) -> Dict:
        """Get detailed information about a specific place"""
        
        try:
            details = self.client.place(
                place_id,
                fields=[
                    'name', 'formatted_address', 'formatted_phone_number',
                    'international_phone_number', 'website', 'rating',
                    'user_ratings_total', 'reviews', 'opening_hours',
                    'geometry', 'types', 'photos'
                ]
            )
            
            result = details.get('result', {})
            location = result.get('geometry', {}).get('location', {})
            
            return {
                'place_id': place_id,
                'name': result.get('name'),
                'address': result.get('formatted_address'),
                'phone': result.get('formatted_phone_number') or result.get('international_phone_number'),
                'website': result.get('website'),
                'rating': result.get('rating'),
                'user_ratings_total': result.get('user_ratings_total'),
                'latitude': location.get('lat'),
                'longitude': location.get('lng'),
                'opening_hours': result.get('opening_hours', {}).get('weekday_text', []),
                'is_open': result.get('opening_hours', {}).get('open_now'),
                'reviews': self._format_reviews(result.get('reviews', [])),
                'types': result.get('types', []),
                'photos': [photo.get('photo_reference') for photo in result.get('photos', [])]
            }
        
        except Exception as e:
            raise Exception(f"Error getting place details: {str(e)}")
    
    def _format_reviews(self, reviews: List[Dict]) -> List[Dict]:
        """Format Google reviews"""
        formatted = []
        for review in reviews[:5]:  # Limit to 5 reviews
            formatted.append({
                'author': review.get('author_name'),
                'rating': review.get('rating'),
                'text': review.get('text'),
                'time': review.get('relative_time_description')
            })
        return formatted
    
    async def get_directions(
        self,
        origin: Tuple[float, float],
        destination: Tuple[float, float],
        mode: str = 'driving'
    ) -> Dict:
        """Get directions from origin to destination"""
        
        try:
            directions = self.client.directions(
                origin=origin,
                destination=destination,
                mode=mode
            )
            
            if not directions:
                return None
            
            route = directions[0]
            leg = route['legs'][0]
            
            return {
                'distance': leg['distance']['text'],
                'distance_value': leg['distance']['value'],
                'duration': leg['duration']['text'],
                'duration_value': leg['duration']['value'],
                'start_address': leg['start_address'],
                'end_address': leg['end_address'],
                'steps': [
                    {
                        'instruction': step['html_instructions'],
                        'distance': step['distance']['text'],
                        'duration': step['duration']['text']
                    }
                    for step in leg['steps']
                ]
            }
        
        except Exception as e:
            raise Exception(f"Error getting directions: {str(e)}")
    
    def get_specialty_from_diagnosis(self, diagnosis: str) -> str:
        """Map a diagnosis to appropriate medical specialty"""
        
        diagnosis_lower = diagnosis.lower()
        
        # Mapping rules
        specialty_map = {
            'heart': 'cardiologist',
            'cardiac': 'cardiologist',
            'chest pain': 'cardiologist',
            'skin': 'dermatologist',
            'rash': 'dermatologist',
            'acne': 'dermatologist',
            'headache': 'neurologist',
            'migraine': 'neurologist',
            'seizure': 'neurologist',
            'bone': 'orthopedic',
            'fracture': 'orthopedic',
            'joint': 'orthopedic',
            'arthritis': 'orthopedic',
            'child': 'pediatrician',
            'baby': 'pediatrician',
            'infant': 'pediatrician',
            'depression': 'psychiatrist',
            'anxiety': 'psychiatrist',
            'mental': 'psychiatrist',
            'stomach': 'gastroenterologist',
            'digestive': 'gastroenterologist',
            'abdomen': 'gastroenterologist',
            'breathing': 'pulmonologist',
            'lung': 'pulmonologist',
            'asthma': 'pulmonologist',
            'diabetes': 'endocrinologist',
            'thyroid': 'endocrinologist',
            'hormone': 'endocrinologist',
            'eye': 'ophthalmologist',
            'vision': 'ophthalmologist',
            'ear': 'ent',
            'nose': 'ent',
            'throat': 'ent',
            'sinus': 'ent',
            'kidney': 'urologist',
            'urinary': 'urologist',
            'bladder': 'urologist',
            'pregnancy': 'gynecologist',
            'menstrual': 'gynecologist',
            'reproductive': 'gynecologist'
        }
        
        # Check for matches
        for keyword, specialty in specialty_map.items():
            if keyword in diagnosis_lower:
                return specialty
        
        # Default to general physician
        return 'general_physician'

# Singleton instance
maps_service = MapsService()