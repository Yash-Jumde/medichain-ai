from fastapi import FastAPI, HTTPException, BackgroundTasks, Depends, Header
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, EmailStr
from typing import Optional, List, Dict, Any
from datetime import datetime
import uuid
import os

from config.settings import settings

# Set Google Cloud credentials environment variable if specified
if settings.google_application_credentials:
    os.environ['GOOGLE_APPLICATION_CREDENTIALS'] = settings.google_application_credentials

from agents.orchestrator import orchestrator
from services.firestore_service import firestore_service
from services.emergency_detector import emergency_detector
from services.maps_service import maps_service
from services.pdf_generator import pdf_generator
from services.medication_checker import medication_checker
from services.auth_service import auth_service
import asyncio

# Initialize FastAPI app
app = FastAPI(
    title=settings.app_name,
    version=settings.app_version,
    description="AI-powered multi-agent medical consultation system"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ===== Request/Response Models =====

class UserRegister(BaseModel):
    name: str
    email: EmailStr
    password: str
    age: Optional[int] = None
    gender: Optional[str] = None
    location: Optional[str] = None
    phone: Optional[str] = None
    language: str = "en"

class UserLogin(BaseModel):
    email: EmailStr
    password: str

class PatientCreate(BaseModel):
    name: str
    email: Optional[EmailStr] = None
    age: Optional[int] = None
    gender: Optional[str] = None
    location: Optional[str] = None
    phone: Optional[str] = None
    language: str = "en"

class ConsultationStart(BaseModel):
    patient_id: str
    message: str
    language: str = "en"

class ConsultationContinue(BaseModel):
    consultation_id: str
    message: str

class MedicalHistoryEntry(BaseModel):
    condition: str
    diagnosed_date: Optional[str] = None
    medications: Optional[List[str]] = None
    notes: Optional[str] = None

class ReminderCreate(BaseModel):
    patient_id: str
    message: str
    scheduled_time: datetime
    reminder_type: str  # 'follow_up', 'medication', 'appointment'

# ===== Health Check =====

@app.get("/")
async def root():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "app": settings.app_name,
        "version": settings.app_version,
        "timestamp": datetime.now().isoformat()
    }

@app.get("/health")
async def health_check():
    """Detailed health check"""
    return {
        "status": "healthy",
        "features": {
            "emergency_detection": settings.enable_emergency_detection,
            "medication_checker": settings.enable_medication_checker,
            "multilanguage": settings.enable_multilanguage,
            "pdf_reports": settings.enable_pdf_reports,
            "reminders": settings.enable_reminders
        },
        "supported_languages": settings.supported_languages
    }

@app.get("/test-firestore")
async def test_firestore():
    """Test Firestore connectivity"""
    try:
        import os
        creds_path = os.environ.get('GOOGLE_APPLICATION_CREDENTIALS')
        project = settings.google_cloud_project
        
        # Try to create a test document
        test_id = "test-" + str(uuid.uuid4())
        result = await firestore_service.create_patient(
            test_id,
            {"name": "Test", "age": 30, "gender": "other"}
        )
        
        return {
            "success": True,
            "credentials_path": creds_path,
            "credentials_exist": os.path.exists(creds_path) if creds_path else False,
            "project": project,
            "test_patient_id": test_id,
            "result": result
        }
    except Exception as e:
        import traceback
        return {
            "success": False,
            "error": str(e),
            "error_type": type(e).__name__,
            "traceback": traceback.format_exc(),
            "credentials_path": os.environ.get('GOOGLE_APPLICATION_CREDENTIALS'),
            "project": settings.google_cloud_project
        }

# ===== Auth Helper =====

async def get_current_user(authorization: Optional[str] = Header(None)) -> Dict[str, Any]:
    """Verify JWT token and get current user"""
    if not authorization:
        raise HTTPException(status_code=401, detail="Not authenticated")
    
    try:
        # Extract token from "Bearer <token>"
        scheme, token = authorization.split()
        if scheme.lower() != "bearer":
            raise HTTPException(status_code=401, detail="Invalid authentication scheme")
        
        # Decode token
        payload = auth_service.decode_access_token(token)
        if not payload:
            raise HTTPException(status_code=401, detail="Invalid or expired token")
        
        patient_id = payload.get("patient_id")
        if not patient_id:
            raise HTTPException(status_code=401, detail="Invalid token payload")
        
        # Get patient from database
        patient = await firestore_service.get_patient(patient_id)
        if not patient:
            raise HTTPException(status_code=404, detail="Patient not found")
        
        return patient
    
    except ValueError:
        raise HTTPException(status_code=401, detail="Invalid authorization header")
    except Exception as e:
        raise HTTPException(status_code=401, detail=str(e))

# ===== Auth Endpoints =====

@app.post("/auth/register")
async def register_user(user: UserRegister):
    """Register a new user account"""
    try:
        # Debug logging
        print(f"Registration attempt - Email: {user.email}, Password length: {len(user.password)} chars, {len(user.password.encode('utf-8'))} bytes")
        
        # Check if email already exists (run in thread for sync Firestore call)
        def check_existing_email():
            return list(firestore_service.db.collection('patients').where('email', '==', user.email).limit(1).stream())
        
        existing_patients = await asyncio.to_thread(check_existing_email)
        
        if len(existing_patients) > 0:
            raise HTTPException(status_code=400, detail="Email already registered")
        
        # Hash password
        print(f"About to hash password...")
        hashed_password = auth_service.hash_password(user.password)
        print(f"Password hashed successfully")
        
        # Create patient profile
        patient_id = str(uuid.uuid4())
        patient_data = {
            "patient_id": patient_id,
            "name": user.name,
            "email": user.email,
            "password": hashed_password,
            "age": user.age,
            "gender": user.gender,
            "location": user.location,
            "phone": user.phone,
            "language": user.language,
            "created_at": datetime.now().isoformat()
        }
        
        await firestore_service.create_patient(patient_id, patient_data)
        
        # Generate tokens
        tokens = auth_service.create_user_tokens(patient_id, user.email)
        
        # Remove password from response
        patient_data.pop("password", None)
        
        return {
            "success": True,
            "message": "User registered successfully",
            "patient": patient_data,
            **tokens
        }
    
    except HTTPException:
        raise
    except Exception as e:
        import traceback
        print(f"Registration error: {str(e)}")
        print(traceback.format_exc())
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/auth/login")
async def login_user(credentials: UserLogin):
    """Login user and return JWT token"""
    try:
        # Find user by email (run in thread for sync Firestore call)
        def find_user_by_email():
            return list(firestore_service.db.collection('patients').where('email', '==', credentials.email).limit(1).stream())
        
        patients = await asyncio.to_thread(find_user_by_email)
        
        if len(patients) == 0:
            raise HTTPException(status_code=401, detail="Invalid email or password")
        
        patient_doc = patients[0]
        patient_data = patient_doc.to_dict()
        
        # Verify password
        stored_password = patient_data.get('password')
        if not stored_password:
            raise HTTPException(status_code=401, detail="Account not set up for login. Please register.")
        
        if not auth_service.verify_password(credentials.password, stored_password):
            raise HTTPException(status_code=401, detail="Invalid email or password")
        
        # Generate tokens
        tokens = auth_service.create_user_tokens(patient_data['patient_id'], credentials.email)
        
        # Remove password from response
        patient_data.pop("password", None)
        
        return {
            "success": True,
            "message": "Login successful",
            "patient": patient_data,
            **tokens
        }
    
    except HTTPException:
        raise
    except Exception as e:
        import traceback
        print(f"Login error: {str(e)}")
        print(traceback.format_exc())
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/auth/me")
async def get_current_user_info(current_user: Dict = Depends(get_current_user)):
    """Get current logged-in user information"""
    # Remove sensitive data
    user_data = current_user.copy()
    user_data.pop("password", None)
    
    return {
        "success": True,
        "patient": user_data
    }

# ===== Patient Endpoints =====

@app.post("/patients")
async def create_patient(patient: PatientCreate):
    """Create a new patient profile"""
    try:
        patient_id = str(uuid.uuid4())
        patient_data = await firestore_service.create_patient(
            patient_id,
            patient.model_dump()
        )
        return {
            "success": True,
            "patient": patient_data
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/patients/{patient_id}")
async def get_patient(patient_id: str):
    """Get patient profile"""
    patient = await firestore_service.get_patient(patient_id)
    if not patient:
        raise HTTPException(status_code=404, detail="Patient not found")
    return patient

@app.get("/patients/{patient_id}/history")
async def get_patient_history(patient_id: str):
    """Get patient's medical history"""
    history = await firestore_service.get_patient_history(patient_id)
    return {
        "patient_id": patient_id,
        "history": history
    }

@app.post("/patients/{patient_id}/history")
async def add_medical_history(patient_id: str, entry: MedicalHistoryEntry):
    """Add medical history entry"""
    try:
        entry_id = await firestore_service.add_medical_history(
            patient_id,
            entry.model_dump()
        )
        return {
            "success": True,
            "entry_id": entry_id
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# ===== Consultation Endpoints =====

@app.post("/consultations/start")
async def start_consultation(request: ConsultationStart):
    """Start a new medical consultation"""
    try:
        # Verify patient exists
        patient = await firestore_service.get_patient(request.patient_id)
        if not patient:
            raise HTTPException(status_code=404, detail="Patient not found")
        
        # Run consultation
        result = await orchestrator.run_consultation(
            patient_id=request.patient_id,
            user_message=request.message,
            language=request.language
        )
        
        return {
            "success": True,
            "consultation": result
        }
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/consultations/continue")
async def continue_consultation(request: ConsultationContinue):
    """Continue an existing consultation"""
    try:
        # Get consultation
        consultation = await firestore_service.get_consultation(request.consultation_id)
        if not consultation:
            raise HTTPException(status_code=404, detail="Consultation not found")
        
        # Run next step
        result = await orchestrator.run_consultation(
            patient_id=consultation['patient_id'],
            user_message=request.message,
            consultation_id=request.consultation_id,
            language=consultation.get('language', 'en')
        )
        
        return {
            "success": True,
            "consultation": result
        }
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/consultations/{consultation_id}")
async def get_consultation(consultation_id: str):
    """Get consultation details"""
    consultation = await firestore_service.get_consultation(consultation_id)
    if not consultation:
        raise HTTPException(status_code=404, detail="Consultation not found")
    return consultation

# ===== Emergency Detection =====

@app.post("/emergency/check")
async def check_emergency(message: Dict[str, str]):
    """Check if message contains emergency symptoms"""
    text = message.get('text', '')
    is_emergency, severity, details = emergency_detector.detect_emergency(text)
    
    return {
        "is_emergency": is_emergency,
        "severity": severity,
        "details": details,
        "emergency_contacts": emergency_detector.get_emergency_contacts()
    }

# ===== Reminders =====

@app.post("/reminders")
async def create_reminder(reminder: ReminderCreate):
    """Create a follow-up reminder"""
    try:
        reminder_id = await firestore_service.create_reminder(
            reminder.patient_id,
            reminder.model_dump()
        )
        return {
            "success": True,
            "reminder_id": reminder_id
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/reminders/pending")
async def get_pending_reminders():
    """Get all pending reminders (for background job)"""
    reminders = await firestore_service.get_pending_reminders()
    return {
        "count": len(reminders),
        "reminders": reminders
    }

# ===== Medication Checker =====

@app.post("/medications/check")
async def check_medications(request: Dict[str, Any]):
    """Check medication interactions"""
    try:
        medications = request.get('medications', [])
        current_medications = request.get('current_medications', [])
        
        if not medications:
            raise HTTPException(status_code=400, detail="No medications provided")
        
        result = await medication_checker.check_interactions(
            medications=medications,
            current_medications=current_medications
        )
        
        return {
            "success": True,
            "result": result
        }
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/medications/info/{medication_name}")
async def get_medication_info(medication_name: str):
    """Get information about a specific medication"""
    try:
        info = await medication_checker.get_medication_info(medication_name)
        return info
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# ===== Doctor Finder =====

@app.post("/doctors/find")
async def find_doctors(request: Dict[str, Any]):
    """Find nearby doctors based on specialty and location"""
    try:
        specialty = request.get('specialty', 'general_physician')
        location = request.get('location')
        latitude = request.get('latitude')
        longitude = request.get('longitude')
        radius = request.get('radius', 5000)
        
        if not location and not (latitude and longitude):
            raise HTTPException(
                status_code=400, 
                detail="Either 'location' or 'latitude' and 'longitude' must be provided"
            )
        
        # Call maps service (handles sync Google Maps API internally)
        # The async wrapper ensures it doesn't block the event loop
        doctors = await maps_service.find_nearby_doctors(
            specialty=specialty,
            location=location,
            latitude=latitude,
            longitude=longitude,
            radius=radius,
            max_results=10
        )
        
        return {
            "success": True,
            "specialty": specialty,
            "location": location or f"{latitude}, {longitude}",
            "doctors_found": len(doctors),
            "doctors": doctors
        }
    
    except HTTPException:
        raise
    except Exception as e:
        import traceback
        error_detail = f"{str(e)}\n{traceback.format_exc()}"
        print(f"Error in find_doctors endpoint: {error_detail}")
        raise HTTPException(status_code=500, detail=str(e))

# ===== Reports =====

@app.get("/reports/{consultation_id}")
async def generate_report(consultation_id: str):
    """Generate PDF report for consultation"""
    try:
        from fastapi.responses import StreamingResponse
        
        # Get consultation data
        consultation = await firestore_service.get_consultation(consultation_id)
        if not consultation:
            raise HTTPException(status_code=404, detail="Consultation not found")
        
        # Get patient data
        patient = await firestore_service.get_patient(consultation['patient_id'])
        
        # Extract diagnosis and treatment from consultation
        # The orchestrator stores these directly in the consultation
        diagnosis = consultation.get('diagnosis')
        treatment = consultation.get('treatment')
        
        # Generate PDF
        pdf_buffer = await pdf_generator.generate_consultation_report(
            consultation=consultation,
            patient=patient or {},
            diagnosis=diagnosis,
            treatment=treatment
        )
        
        # Return as downloadable file
        return StreamingResponse(
            pdf_buffer,
            media_type="application/pdf",
            headers={
                "Content-Disposition": f"attachment; filename=health_report_{consultation_id}.pdf"
            }
        )
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# ===== Run the app =====

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "main:app",
        host=settings.api_host,
        port=settings.api_port,
        reload=settings.debug
    )