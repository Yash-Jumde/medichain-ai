# MediChain AI

## Project Overview

MediChain AI is an intelligent healthcare consultation platform that leverages a multi-agent AI system powered by Google Gemini to provide comprehensive medical assistance. The platform simulates a complete medical consultation experience through specialized AI agents that collaborate to deliver accurate diagnoses, treatment recommendations, and specialist referrals.

## Description

MediChain AI revolutionizes healthcare accessibility by providing 24/7 AI-powered medical consultations. The system employs five specialized AI agents that work in concert to deliver comprehensive healthcare services:

### Key Features

**Multi-Agent AI System**
- Patient Interviewer: Conducts detailed symptom interviews using natural conversation
- Medical Researcher: Analyzes symptoms against medical databases and research
- Diagnostician: Provides evidence-based differential diagnoses
- Treatment Advisor: Recommends personalized treatment plans and medications
- Specialist Referral Agent: Identifies when specialized care is needed

**Comprehensive Healthcare Services**
- Real-time chat-based symptom assessment
- AI-powered differential diagnosis with confidence levels
- Personalized treatment plans with medication recommendations
- Emergency condition detection and alerts
- Nearby specialist doctor finder using Google Maps API
- Medical history tracking and management
- PDF report generation for consultations
- Automated appointment reminders

**User Experience**
- Intuitive dashboard-style interface
- Secure user authentication and registration
- Multi-language support capability
- Responsive design for mobile and desktop
- Historical consultation records with expandable details

## Technologies Used

### Backend Technologies

**Core Framework**
- Python 3.11
- FastAPI - Modern async web framework
- Uvicorn - ASGI server for production deployment
- Pydantic - Data validation and settings management

**AI and Machine Learning**
- Google Gemini AI (gemini-2.0-flash-exp) - Large language model
- Google Cloud AI Platform - ML infrastructure
- Multi-agent orchestration system

**Database and Storage**
- Google Cloud Firestore - NoSQL document database
- Google Cloud Storage - File storage for reports

**Authentication and Security**
- bcrypt - Password hashing
- python-jose - JWT token generation and validation
- CORS middleware for secure cross-origin requests

**External APIs**
- Google Maps API - Location services and doctor finder
- Google Gemini API - AI model access

**Additional Libraries**
- ReportLab - PDF generation for medical reports
- APScheduler - Task scheduling for reminders
- httpx - Async HTTP client
- aiofiles - Async file operations

### Frontend Technologies

**Core Framework**
- React 18.2.0 - UI library
- React Router DOM 6.20.0 - Client-side routing
- Vite 5.0.8 - Build tool and dev server

**Styling**
- Tailwind CSS 3.3.6 - Utility-first CSS framework
- PostCSS 8.4.32 - CSS processing
- Autoprefixer 10.4.16 - CSS vendor prefixing

**HTTP Client**
- Axios 1.6.2 - Promise-based HTTP client

**UI Components**
- Lucide React 0.294.0 - Icon library

**Development Tools**
- ESLint - Code linting
- Vite Plugin React - Fast refresh and JSX support

### Infrastructure

**Containerization**
- Docker - Application containerization
- Multi-stage builds for optimized images

**Cloud Platform**
- Google Cloud Run - Serverless container deployment
- Google Cloud Firestore - Managed database
- Google Cloud Storage - Object storage

**Version Control**
- Git - Version control
- GitHub - Code repository hosting

## Architecture

### System Architecture Diagram

```mermaid
graph TB
    subgraph "Client Layer"
        A[React Frontend<br/>Vite + Tailwind CSS]
    end

    subgraph "API Gateway"
        B[FastAPI Backend<br/>RESTful API]
    end

    subgraph "Authentication Layer"
        C[Auth Service<br/>JWT + bcrypt]
    end

    subgraph "Multi-Agent AI System"
        D[Orchestrator<br/>Workflow Coordinator]
        E[Patient Interviewer<br/>Symptom Collection]
        F[Medical Researcher<br/>Knowledge Base]
        G[Diagnostician<br/>Diagnosis Engine]
        H[Treatment Advisor<br/>Treatment Plans]
        I[Specialist Referral<br/>Doctor Finder]
    end

    subgraph "External Services"
        J[Google Gemini AI<br/>gemini-2.0-flash-exp]
        K[Google Maps API<br/>Location Services]
    end

    subgraph "Data Layer"
        L[Firestore Database<br/>Patients, Consultations,<br/>Medical History]
        M[Cloud Storage<br/>PDF Reports]
    end

    subgraph "Supporting Services"
        N[Emergency Detector<br/>Critical Condition Alert]
        O[PDF Generator<br/>Report Creation]
        P[Medication Checker<br/>Drug Interactions]
        Q[Scheduler<br/>Appointment Reminders]
    end

    A -->|HTTP/HTTPS| B
    B --> C
    C --> L
    
    B --> D
    D --> E
    D --> F
    D --> G
    D --> H
    D --> I
    
    E --> J
    F --> J
    G --> J
    H --> J
    I --> J
    I --> K
    
    B --> N
    B --> O
    B --> P
    B --> Q
    
    D --> L
    O --> M
    N --> L
    Q --> L

    style A fill:#e1f5ff
    style B fill:#fff4e1
    style D fill:#f0e1ff
    style J fill:#e1ffe1
    style L fill:#ffe1e1
```

### Data Flow

1. **User Registration/Login**
   - User submits credentials through React frontend
   - FastAPI validates and authenticates via Auth Service
   - JWT token generated and stored for session management

2. **Consultation Workflow**
   - Patient initiates consultation through chat interface
   - Orchestrator coordinates multi-agent workflow:
     - Patient Interviewer conducts symptom assessment
     - Medical Researcher gathers relevant medical information
     - Diagnostician analyzes symptoms and provides diagnosis
     - Treatment Advisor creates personalized treatment plan
     - Specialist Referral identifies nearby doctors if needed
   - All agents leverage Google Gemini AI for intelligent responses
   - Emergency Detector monitors for critical conditions
   - Consultation data saved to Firestore

3. **Medical History Management**
   - Completed consultations automatically saved to medical history
   - Users can view historical consultations with full details
   - PDF reports generated on-demand via ReportLab
   - Reports stored in Cloud Storage for future access

4. **Doctor Finder**
   - Specialist Referral agent identifies medical specialty needed
   - Google Maps API queries nearby doctors based on specialty
   - Results displayed with distance, ratings, and contact info

## Installation

### Prerequisites

- Python 3.11 or higher
- Node.js 18 or higher
- npm or yarn package manager
- Google Cloud Platform account
- Google Gemini API key
- Google Maps API key

### Backend Setup

1. Clone the repository:
```bash
git clone https://github.com/Yash-Jumde/medichain-ai.git
cd medichain-ai
```

2. Create and activate a virtual environment:
```bash
# On Windows
python -m venv medichain-ai-venv
medichain-ai-venv\Scripts\activate

# On macOS/Linux
python3 -m venv medichain-ai-venv
source medichain-ai-venv/bin/activate
```

3. Install Python dependencies:
```bash
pip install -r requirements.txt
```

4. Set up environment variables:
Create a `.env` file in the root directory with the following variables:
```env
# Google Cloud Configuration
GOOGLE_CLOUD_PROJECT=your-project-id
GOOGLE_APPLICATION_CREDENTIALS=path/to/service-account-key.json

# API Keys
GEMINI_API_KEY=your-gemini-api-key
GOOGLE_MAPS_API_KEY=your-maps-api-key

# Authentication
JWT_SECRET_KEY=your-secret-key-here
JWT_ALGORITHM=HS256
JWT_EXPIRATION_DAYS=7

# Application Settings
ENVIRONMENT=development
DEBUG=true
```

5. Set up Google Cloud credentials:
- Create a service account in Google Cloud Console
- Download the JSON key file
- Set the path in `GOOGLE_APPLICATION_CREDENTIALS`

6. Initialize Firestore database:
```bash
python test_firestore_connection.py
```

7. Start the backend server:
```bash
uvicorn api.main:app --reload --port 8000
```

The backend API will be available at `http://localhost:8000`

### Frontend Setup

1. Navigate to the frontend directory:
```bash
cd frontend
```

2. Install Node.js dependencies:
```bash
npm install
```

3. Create a `.env` file in the frontend directory:
```env
VITE_API_URL=http://localhost:8000
```

4. Start the development server:
```bash
npm run dev
```

The frontend will be available at `http://localhost:5173`

### Docker Setup (Optional)

Build and run using Docker:

```bash
# Build the Docker image
docker build -t medichain-ai-backend .

# Run the container
docker run -p 8080:8080 \
  -e GOOGLE_CLOUD_PROJECT=your-project-id \
  -e GEMINI_API_KEY=your-api-key \
  -e GOOGLE_MAPS_API_KEY=your-maps-key \
  medichain-ai-backend
```

## Usage

### User Registration

1. Navigate to the registration page
2. Enter your details:
   - Full name
   - Email address
   - Password (minimum 8 characters)
   - Date of birth
   - Gender
3. Click "Register" to create your account

### Starting a Consultation

1. Log in to your account
2. Click "Start Consultation" from the dashboard
3. Describe your symptoms in the chat interface
4. The AI Patient Interviewer will ask follow-up questions
5. Answer questions naturally as you would with a doctor

### Receiving Diagnosis and Treatment

After the interview phase:
- View your differential diagnosis with confidence levels
- Review the recommended treatment plan
- Check medication details including dosage and duration
- See nearby specialist doctors if referral is needed
- Download a PDF report of your consultation

### Viewing Medical History

1. Navigate to "Medical History" from the dashboard
2. View all past consultations in chronological order
3. Click on any consultation to expand full details
4. Download individual consultation reports as PDF

### Emergency Situations

If the system detects emergency symptoms:
- An immediate alert will be displayed
- Recommendation to seek emergency medical care
- Contact information for emergency services
- Critical symptoms highlighted in the interface

## API Documentation

Once the backend is running, access the interactive API documentation at:
- Swagger UI: `http://localhost:8000/docs`
- ReDoc: `http://localhost:8000/redoc`

### Key Endpoints

**Authentication**
- `POST /auth/register` - Register a new user
- `POST /auth/login` - Authenticate and receive JWT token

**Consultations**
- `POST /consultations/start` - Begin a new consultation
- `POST /consultations/continue` - Send message in active consultation
- `GET /consultations/{id}` - Retrieve consultation details
- `GET /consultations/user/{user_id}` - Get user's consultation history

**Medical History**
- `GET /medical-history/{patient_id}` - Get patient's medical history
- `POST /medical-history` - Add medical history entry

**Reports**
- `POST /reports/generate` - Generate PDF report for consultation

**Doctors**
- `GET /doctors/nearby` - Find nearby doctors by specialty and location

## Testing

### Run Backend Tests

```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=. --cov-report=html

# Run specific test file
pytest tests/test_api.py
```

### Run Frontend Tests

```bash
cd frontend
npm run test
```

### Smoke Tests

Quick verification of core functionality:
```bash
python smoke_test.py
```

## Project Structure

```
medichain-ai/
├── agents/                    # AI Agent implementations
│   ├── patient_interviewer.py
│   ├── medical_researcher.py
│   ├── diagnostician.py
│   ├── treatment_advisor.py
│   ├── specialist_referral.py
│   └── orchestrator.py
├── api/                       # FastAPI application
│   └── main.py
├── config/                    # Configuration management
│   └── settings.py
├── services/                  # Business logic services
│   ├── auth_service.py
│   ├── firestore_service.py
│   ├── maps_service.py
│   ├── emergency_detector.py
│   ├── medication_checker.py
│   └── pdf_generator.py
├── frontend/                  # React application
│   ├── src/
│   │   ├── components/       # Reusable UI components
│   │   ├── pages/            # Page components
│   │   └── services/         # API client services
│   ├── package.json
│   └── vite.config.js
├── tests/                     # Test suite
├── Dockerfile                 # Container configuration
├── requirements.txt           # Python dependencies
└── README.md
```

## Contributing

Contributions are welcome! Please follow these guidelines:

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

### Code Standards

- Follow PEP 8 for Python code
- Use ESLint configuration for JavaScript/React
- Write unit tests for new features
- Update documentation for API changes

## License

This project is licensed under the MIT License. See the LICENSE file for details.

## Acknowledgments

- Google Gemini AI for powering the intelligent agent system
- Google Cloud Platform for infrastructure and services
- Google Maps API for location-based doctor finder
- The open-source community for excellent libraries and tools

## Contact

**Developer**: Yash Jumde  
**Project Repository**: [https://github.com/Yash-Jumde/medichain-ai](https://github.com/Yash-Jumde/medichain-ai)  

## Disclaimer

MediChain AI is designed to provide medical information and assistance but is not a substitute for professional medical advice, diagnosis, or treatment. Always seek the advice of your physician or other qualified health provider with any questions you may have regarding a medical condition. Never disregard professional medical advice or delay in seeking it because of information provided by this application.

In case of emergency, call your local emergency services immediately.
