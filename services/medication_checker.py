"""
Medication Interaction Checker - Checks for drug interactions and contraindications
"""
from typing import Dict, List, Any, Optional


class MedicationChecker:
    """Checks medication interactions and provides safety warnings"""
    
    def __init__(self):
        # Simplified medication interaction database
        # In production, this would use FDA databases, RxNorm, or commercial APIs
        self.medications = {
            'aspirin': {
                'generic_name': 'Acetylsalicylic Acid',
                'interactions': ['warfarin', 'ibuprofen', 'alcohol'],
                'warnings': ['Avoid if allergic to NSAIDs', 'May cause stomach bleeding'],
                'contraindications': ['bleeding disorders', 'severe kidney disease']
            },
            'ibuprofen': {
                'generic_name': 'Ibuprofen',
                'interactions': ['aspirin', 'warfarin', 'lisinopril', 'alcohol'],
                'warnings': ['Take with food', 'May increase blood pressure'],
                'contraindications': ['severe heart failure', 'active ulcers']
            },
            'acetaminophen': {
                'generic_name': 'Paracetamol',
                'interactions': ['alcohol', 'warfarin'],
                'warnings': ['Do not exceed 4000mg per day', 'May cause liver damage'],
                'contraindications': ['severe liver disease']
            },
            'warfarin': {
                'generic_name': 'Warfarin',
                'interactions': ['aspirin', 'ibuprofen', 'acetaminophen', 'alcohol', 'cranberry'],
                'warnings': ['Requires regular blood monitoring', 'Avoid vitamin K rich foods'],
                'contraindications': ['pregnancy', 'active bleeding']
            },
            'metformin': {
                'generic_name': 'Metformin',
                'interactions': ['alcohol', 'contrast dye'],
                'warnings': ['Take with meals', 'May cause lactic acidosis'],
                'contraindications': ['severe kidney disease', 'liver disease']
            },
            'lisinopril': {
                'generic_name': 'Lisinopril',
                'interactions': ['ibuprofen', 'potassium supplements', 'alcohol'],
                'warnings': ['May cause dizziness', 'Monitor blood pressure'],
                'contraindications': ['pregnancy', 'bilateral renal artery stenosis']
            }
        }
        
        # Common interaction types
        self.interaction_severity = {
            'major': 'May cause serious harm - avoid combination',
            'moderate': 'May require dosage adjustment or monitoring',
            'minor': 'Usually minimal clinical significance'
        }
    
    async def check_interactions(
        self,
        medications: List[str],
        current_medications: Optional[List[str]] = None
    ) -> Dict[str, Any]:
        """
        Check for medication interactions
        
        Args:
            medications: New medications to check
            current_medications: Current medications patient is taking
        
        Returns:
            Interaction analysis and warnings
        """
        
        # Normalize medication names
        meds_to_check = [self._normalize_medication_name(m) for m in medications]
        current_meds = [self._normalize_medication_name(m) for m in (current_medications or [])]
        
        all_meds = meds_to_check + current_meds
        
        # Find interactions
        interactions = []
        warnings = []
        
        for med in meds_to_check:
            med_info = self.medications.get(med.lower())
            
            if not med_info:
                warnings.append(f"No interaction data available for {med}")
                continue
            
            # Check against current medications
            for current_med in current_meds:
                if current_med.lower() in med_info.get('interactions', []):
                    interactions.append({
                        'medication1': med,
                        'medication2': current_med,
                        'severity': 'moderate',  # Default severity
                        'description': f'{med} may interact with {current_med}',
                        'recommendation': 'Consult your doctor before combining these medications'
                    })
            
            # Add medication warnings
            for warning in med_info.get('warnings', []):
                warnings.append(f"{med}: {warning}")
        
        # Check for duplicate drug classes
        duplicates = self._check_duplicate_classes(all_meds)
        
        return {
            'safe': len(interactions) == 0,
            'interactions_found': len(interactions),
            'interactions': interactions,
            'warnings': warnings,
            'duplicate_classes': duplicates,
            'recommendations': self._generate_recommendations(interactions, warnings),
            'checked_medications': meds_to_check,
            'against_medications': current_meds
        }
    
    async def get_medication_info(self, medication_name: str) -> Dict[str, Any]:
        """Get detailed information about a medication"""
        
        normalized_name = self._normalize_medication_name(medication_name)
        med_info = self.medications.get(normalized_name.lower())
        
        if not med_info:
            return {
                'found': False,
                'medication': medication_name,
                'message': 'Medication information not available in database'
            }
        
        return {
            'found': True,
            'medication': medication_name,
            'generic_name': med_info.get('generic_name'),
            'known_interactions': med_info.get('interactions', []),
            'warnings': med_info.get('warnings', []),
            'contraindications': med_info.get('contraindications', [])
        }
    
    async def check_contraindications(
        self,
        medications: List[str],
        medical_conditions: List[str]
    ) -> Dict[str, Any]:
        """Check if medications are contraindicated for patient's conditions"""
        
        contraindications_found = []
        
        for med in medications:
            normalized_med = self._normalize_medication_name(med)
            med_info = self.medications.get(normalized_med.lower())
            
            if not med_info:
                continue
            
            med_contraindications = med_info.get('contraindications', [])
            
            for condition in medical_conditions:
                condition_lower = condition.lower()
                for contraindication in med_contraindications:
                    if condition_lower in contraindication or contraindication in condition_lower:
                        contraindications_found.append({
                            'medication': med,
                            'condition': condition,
                            'contraindication': contraindication,
                            'severity': 'major',
                            'recommendation': 'Do not use - consult doctor immediately'
                        })
        
        return {
            'safe': len(contraindications_found) == 0,
            'contraindications_found': len(contraindications_found),
            'contraindications': contraindications_found,
            'recommendation': 'Medications appear safe' if len(contraindications_found) == 0 
                            else 'CONTRAINDICATIONS DETECTED - Consult doctor before use'
        }
    
    def _normalize_medication_name(self, name: str) -> str:
        """Normalize medication name for lookup"""
        # Remove common suffixes, convert to lowercase
        normalized = name.lower().strip()
        suffixes = ['tablet', 'capsule', 'mg', 'ml', 'syrup', 'injection']
        
        for suffix in suffixes:
            normalized = normalized.replace(suffix, '').strip()
        
        return normalized
    
    def _check_duplicate_classes(self, medications: List[str]) -> List[Dict]:
        """Check for duplicate drug classes"""
        # Simplified - in production would use proper drug classification
        duplicates = []
        
        nsaids = ['aspirin', 'ibuprofen', 'naproxen']
        nsaid_count = sum(1 for med in medications if med.lower() in nsaids)
        
        if nsaid_count > 1:
            duplicates.append({
                'class': 'NSAIDs',
                'medications': [m for m in medications if m.lower() in nsaids],
                'warning': 'Taking multiple NSAIDs increases risk of side effects'
            })
        
        return duplicates
    
    def _generate_recommendations(
        self,
        interactions: List[Dict],
        warnings: List[str]
    ) -> List[str]:
        """Generate safety recommendations"""
        
        recommendations = []
        
        if interactions:
            recommendations.append('⚠️ Potential drug interactions detected - consult your doctor or pharmacist')
            recommendations.append('Do not start new medications without professional guidance')
        
        if warnings:
            recommendations.append('Read all medication warnings carefully')
            recommendations.append('Take medications as directed')
        
        recommendations.extend([
            'Keep an updated list of all medications you take',
            'Inform all healthcare providers about your medications',
            'Report any unusual symptoms to your doctor immediately',
            'Do not share medications with others'
        ])
        
        return recommendations


# Singleton instance
medication_checker = MedicationChecker()
