"""
Medical Researcher Agent - Searches medical literature and databases
"""
from typing import Dict, List, Any


class MedicalResearcher:
    """Searches medical literature and provides evidence-based context"""
    
    def __init__(self):
        # Simplified medical knowledge base
        # In production, this would query PubMed, medical databases, or use LLM with RAG
        self.medical_knowledge = {
            'cough': {
                'description': 'A reflex action to clear airways',
                'common_causes': ['viral infection', 'allergies', 'asthma', 'GERD'],
                'red_flags': ['coughing blood', 'difficulty breathing', 'chest pain']
            },
            'fever': {
                'description': 'Elevated body temperature, usually above 38°C (100.4°F)',
                'common_causes': ['infection', 'inflammation', 'heat exhaustion'],
                'red_flags': ['fever above 40°C', 'persistent for >3 days', 'with rash']
            },
            'headache': {
                'description': 'Pain in the head or upper neck',
                'common_causes': ['tension', 'migraine', 'dehydration', 'eye strain'],
                'red_flags': ['sudden severe headache', 'with vision changes', 'with fever and stiff neck']
            },
            'pain': {
                'description': 'Unpleasant sensory experience',
                'common_causes': ['injury', 'inflammation', 'nerve damage', 'disease'],
                'red_flags': ['severe unrelenting pain', 'with numbness', 'with weakness']
            },
            'breathing': {
                'description': 'Difficulty breathing or shortness of breath',
                'common_causes': ['asthma', 'infection', 'anxiety', 'heart problems'],
                'red_flags': ['severe difficulty breathing', 'blue lips', 'chest pain']
            },
            'nausea': {
                'description': 'Feeling of wanting to vomit',
                'common_causes': ['food poisoning', 'viral infection', 'medication', 'pregnancy'],
                'red_flags': ['with severe abdominal pain', 'with blood in vomit', 'persistent']
            }
        }
    
    async def research(self, symptoms: List[Dict[str, Any]], language: str = 'en') -> Dict[str, Any]:
        """
        Research medical information about symptoms
        
        Args:
            symptoms: List of symptoms to research
            language: Language for results
        
        Returns:
            Research findings and medical context
        """
        
        findings = []
        all_red_flags = []
        
        for symptom in symptoms:
            symptom_name = symptom['symptom'].lower()
            
            # Find matching knowledge
            for key, info in self.medical_knowledge.items():
                if key in symptom_name or symptom_name in key:
                    findings.append({
                        'symptom': symptom_name,
                        'description': info['description'],
                        'common_causes': info['common_causes'],
                        'red_flags': info['red_flags']
                    })
                    all_red_flags.extend(info['red_flags'])
                    break
        
        # Generate research summary
        summary = self._generate_research_summary(findings)
        
        return {
            'findings': findings,
            'summary': summary,
            'red_flags': list(set(all_red_flags)),
            'sources': self._get_source_references(),
            'confidence': 'evidence-based' if findings else 'general-knowledge'
        }
    
    def _generate_research_summary(self, findings: List[Dict]) -> str:
        """Generate a summary of research findings"""
        if not findings:
            return "Limited medical literature available for the reported symptoms."
        
        symptom_list = ', '.join([f['symptom'] for f in findings])
        
        summary = f"Medical research on {symptom_list}: "
        
        # Collect common themes
        all_causes = []
        for finding in findings:
            all_causes.extend(finding['common_causes'])
        
        # Count occurrences
        cause_counts = {}
        for cause in all_causes:
            cause_counts[cause] = cause_counts.get(cause, 0) + 1
        
        # Get top causes
        top_causes = sorted(cause_counts.items(), key=lambda x: x[1], reverse=True)[:3]
        
        if top_causes:
            summary += f"Common causes include {', '.join([c[0] for c in top_causes])}. "
        
        summary += "A medical professional should evaluate these symptoms for accurate diagnosis."
        
        return summary
    
    def _get_source_references(self) -> List[str]:
        """Get source references (simulated)"""
        # In production, these would be real medical database references
        return [
            "UpToDate Clinical Decision Support",
            "Mayo Clinic Medical Reference",
            "NHS Health Information",
            "PubMed Medical Literature"
        ]


# Singleton instance
medical_researcher = MedicalResearcher()
