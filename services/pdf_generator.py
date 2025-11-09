"""
PDF Generator Service - Creates downloadable health reports
"""
from typing import Dict, Any
from datetime import datetime
from io import BytesIO
from reportlab.lib.pagesizes import letter, A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_JUSTIFY


class PDFGenerator:
    """Generates PDF health reports from consultation data"""
    
    def __init__(self):
        self.styles = getSampleStyleSheet()
        self._setup_custom_styles()
    
    def _setup_custom_styles(self):
        """Setup custom paragraph styles"""
        # Title style
        self.styles.add(ParagraphStyle(
            name='CustomTitle',
            parent=self.styles['Heading1'],
            fontSize=24,
            textColor=colors.HexColor('#1a73e8'),
            spaceAfter=30,
            alignment=TA_CENTER
        ))
        
        # Section header style
        self.styles.add(ParagraphStyle(
            name='SectionHeader',
            parent=self.styles['Heading2'],
            fontSize=16,
            textColor=colors.HexColor('#1a73e8'),
            spaceAfter=12,
            spaceBefore=12
        ))
        
        # Warning style
        self.styles.add(ParagraphStyle(
            name='Warning',
            parent=self.styles['Normal'],
            fontSize=10,
            textColor=colors.red,
            leftIndent=20
        ))
    
    async def generate_consultation_report(
        self,
        consultation: Dict[str, Any],
        patient: Dict[str, Any],
        diagnosis: Dict[str, Any] = None,
        treatment: Dict[str, Any] = None
    ) -> BytesIO:
        """
        Generate a PDF report for a consultation
        
        Args:
            consultation: Consultation data
            patient: Patient data
            diagnosis: Diagnosis results
            treatment: Treatment recommendations
        
        Returns:
            BytesIO object containing the PDF
        """
        
        buffer = BytesIO()
        doc = SimpleDocTemplate(
            buffer,
            pagesize=letter,
            rightMargin=72,
            leftMargin=72,
            topMargin=72,
            bottomMargin=18
        )
        
        # Build PDF content
        story = []
        
        # Header
        story.extend(self._create_header())
        
        # Patient Information
        story.extend(self._create_patient_section(patient))
        
        # Consultation Summary
        story.extend(self._create_consultation_section(consultation))
        
        # Diagnosis
        if diagnosis:
            story.extend(self._create_diagnosis_section(diagnosis))
        
        # Treatment Recommendations
        if treatment:
            story.extend(self._create_treatment_section(treatment))
        
        # Emergency Alert (if any)
        if consultation.get('emergency_alert'):
            story.extend(self._create_emergency_section(consultation['emergency_alert']))
        
        # Disclaimer
        story.extend(self._create_disclaimer())
        
        # Build PDF
        doc.build(story)
        
        buffer.seek(0)
        return buffer
    
    def _create_header(self) -> list:
        """Create report header"""
        elements = []
        
        # Title
        title = Paragraph("MediChain AI Health Report", self.styles['CustomTitle'])
        elements.append(title)
        
        # Date
        date_text = f"Generated: {datetime.now().strftime('%B %d, %Y at %I:%M %p')}"
        date_para = Paragraph(date_text, self.styles['Normal'])
        elements.append(date_para)
        elements.append(Spacer(1, 0.3*inch))
        
        return elements
    
    def _create_patient_section(self, patient: Dict[str, Any]) -> list:
        """Create patient information section"""
        elements = []
        
        # Section header
        header = Paragraph("Patient Information", self.styles['SectionHeader'])
        elements.append(header)
        
        # Patient data table
        data = [
            ['Name:', patient.get('name', 'N/A')],
            ['Age:', str(patient.get('age', 'N/A'))],
            ['Gender:', patient.get('gender', 'N/A')],
            ['Email:', patient.get('email', 'N/A')],
        ]
        
        table = Table(data, colWidths=[2*inch, 4*inch])
        table.setStyle(TableStyle([
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, -1), 10),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
        ]))
        
        elements.append(table)
        elements.append(Spacer(1, 0.2*inch))
        
        return elements
    
    def _create_consultation_section(self, consultation: Dict[str, Any]) -> list:
        """Create consultation summary section"""
        elements = []
        
        # Section header
        header = Paragraph("Consultation Summary", self.styles['SectionHeader'])
        elements.append(header)
        
        # Consultation info
        consult_id = consultation.get('consultation_id', 'N/A')
        status = consultation.get('status', 'N/A')
        
        data = [
            ['Consultation ID:', consult_id],
            ['Status:', status.upper()],
            ['Date:', datetime.now().strftime('%B %d, %Y')],
        ]
        
        table = Table(data, colWidths=[2*inch, 4*inch])
        table.setStyle(TableStyle([
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (0, -1), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, -1), 10),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 6),
        ]))
        
        elements.append(table)
        
        # Symptoms
        if consultation.get('symptoms'):
            elements.append(Spacer(1, 0.15*inch))
            symptoms_header = Paragraph("<b>Reported Symptoms:</b>", self.styles['Normal'])
            elements.append(symptoms_header)
            
            symptoms_list = ', '.join([s.get('symptom', '') for s in consultation.get('symptoms', [])])
            symptoms_para = Paragraph(symptoms_list, self.styles['Normal'])
            elements.append(symptoms_para)
        
        elements.append(Spacer(1, 0.2*inch))
        
        return elements
    
    def _create_diagnosis_section(self, diagnosis: Dict[str, Any]) -> list:
        """Create diagnosis section"""
        elements = []
        
        # Section header
        header = Paragraph("Diagnosis", self.styles['SectionHeader'])
        elements.append(header)
        
        primary = diagnosis.get('primary_diagnosis', {})
        
        # Primary diagnosis
        diagnosis_text = f"<b>Primary Diagnosis:</b> {primary.get('diagnosis', 'N/A')}"
        elements.append(Paragraph(diagnosis_text, self.styles['Normal']))
        
        confidence_text = f"<b>Confidence Level:</b> {diagnosis.get('confidence_level', 'N/A').upper()} ({primary.get('confidence', 0):.0%})"
        elements.append(Paragraph(confidence_text, self.styles['Normal']))
        
        severity_text = f"<b>Severity:</b> {primary.get('severity', 'N/A').upper()}"
        elements.append(Paragraph(severity_text, self.styles['Normal']))
        
        # Differential diagnoses
        if diagnosis.get('differential_diagnoses'):
            elements.append(Spacer(1, 0.1*inch))
            diff_header = Paragraph("<b>Differential Diagnoses:</b>", self.styles['Normal'])
            elements.append(diff_header)
            
            for i, diff in enumerate(diagnosis['differential_diagnoses'][:3], 1):
                diff_text = f"{i}. {diff.get('diagnosis')} - {diff.get('confidence', 0):.0%} confidence"
                elements.append(Paragraph(diff_text, self.styles['Normal']))
        
        # Notes
        if diagnosis.get('notes'):
            elements.append(Spacer(1, 0.1*inch))
            notes_header = Paragraph("<b>Diagnostic Notes:</b>", self.styles['Normal'])
            elements.append(notes_header)
            elements.append(Paragraph(diagnosis['notes'], self.styles['Normal']))
        
        elements.append(Spacer(1, 0.2*inch))
        
        return elements
    
    def _create_treatment_section(self, treatment: Dict[str, Any]) -> list:
        """Create treatment recommendations section"""
        elements = []
        
        # Section header
        header = Paragraph("Treatment Recommendations", self.styles['SectionHeader'])
        elements.append(header)
        
        # Immediate care
        if treatment.get('immediate_care'):
            subheader = Paragraph("<b>Immediate Care:</b>", self.styles['Normal'])
            elements.append(subheader)
            
            for item in treatment['immediate_care']:
                bullet = Paragraph(f"• {item}", self.styles['Normal'])
                elements.append(bullet)
            
            elements.append(Spacer(1, 0.1*inch))
        
        # Medications
        if treatment.get('medications'):
            subheader = Paragraph("<b>Suggested Medications:</b>", self.styles['Normal'])
            elements.append(subheader)
            
            for item in treatment['medications']:
                bullet = Paragraph(f"• {item}", self.styles['Normal'])
                elements.append(bullet)
            
            elements.append(Spacer(1, 0.1*inch))
        
        # When to seek help
        if treatment.get('when_to_seek_help'):
            subheader = Paragraph("<b>When to Seek Medical Help:</b>", self.styles['Normal'])
            elements.append(subheader)
            
            for item in treatment['when_to_seek_help']:
                bullet = Paragraph(f"• {item}", self.styles['Warning'])
                elements.append(bullet)
        
        elements.append(Spacer(1, 0.2*inch))
        
        return elements
    
    def _create_emergency_section(self, emergency: Dict[str, Any]) -> list:
        """Create emergency alert section"""
        elements = []
        
        # Alert box
        alert_text = f"<b>⚠️ EMERGENCY ALERT:</b> {emergency.get('message', '')}"
        alert_para = Paragraph(alert_text, self.styles['Warning'])
        elements.append(alert_para)
        
        if emergency.get('action'):
            action_para = Paragraph(f"<b>Action Required:</b> {emergency['action']}", self.styles['Warning'])
            elements.append(action_para)
        
        elements.append(Spacer(1, 0.2*inch))
        
        return elements
    
    def _create_disclaimer(self) -> list:
        """Create disclaimer section"""
        elements = []
        
        elements.append(Spacer(1, 0.3*inch))
        
        # Disclaimer header
        header = Paragraph("Important Medical Disclaimer", self.styles['SectionHeader'])
        elements.append(header)
        
        # Disclaimer text
        disclaimer_text = (
            "This report is generated by an AI system and is intended for informational purposes only. "
            "It does NOT constitute medical advice, diagnosis, or treatment. This information should not "
            "be used as a substitute for professional medical care. Always seek the advice of your physician "
            "or other qualified health provider with any questions you may have regarding a medical condition. "
            "Never disregard professional medical advice or delay seeking it because of information in this report. "
            "If you think you may have a medical emergency, call your doctor or emergency services immediately."
        )
        
        disclaimer_para = Paragraph(disclaimer_text, self.styles['Normal'])
        elements.append(disclaimer_para)
        
        # Signature line
        elements.append(Spacer(1, 0.3*inch))
        sig_text = "This report was generated by MediChain AI on behalf of the patient."
        sig_para = Paragraph(sig_text, self.styles['Normal'])
        elements.append(sig_para)
        
        return elements


# Singleton instance
pdf_generator = PDFGenerator()
