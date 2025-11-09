# MediChain AI - Frontend

Modern React-based frontend for the MediChain AI medical consultation system.

## Tech Stack

- **React 18.2** - UI framework
- **Vite 5.0** - Build tool and dev server
- **React Router 6.20** - Client-side routing
- **TailwindCSS 3.3** - Utility-first CSS framework
- **Axios 1.6** - HTTP client for API calls
- **Lucide React** - Icon library

## Features

- **Patient Registration** - Complete patient profile creation
- **Chat Interface** - Conversational AI-powered symptom analysis
- **Emergency Detection** - Automatic critical symptom identification
- **Diagnosis Display** - AI-generated diagnosis with confidence levels
- **Treatment Plans** - Medication and lifestyle recommendations
- **Doctor Finder** - Google Maps integration to find nearby specialists
- **PDF Reports** - Downloadable health reports
- **Multi-language Support** - UI ready for internationalization

## Project Structure

```
frontend/
├── src/
│   ├── components/
│   │   ├── ChatInterface.jsx      # Main chat UI
│   │   ├── DiagnosisCard.jsx      # Diagnosis display
│   │   ├── EmergencyAlert.jsx     # Emergency warnings
│   │   ├── TreatmentPlan.jsx      # Treatment recommendations
│   │   └── DoctorList.jsx         # Nearby doctor finder
│   ├── pages/
│   │   ├── Home.jsx               # Landing page
│   │   ├── PatientRegistration.jsx # Patient signup
│   │   └── Consultation.jsx       # Main consultation interface
│   ├── services/
│   │   └── api.js                 # Axios API client
│   ├── App.jsx                    # Main app component
│   ├── App.css                    # App styles
│   ├── index.css                  # Global styles + Tailwind
│   └── main.jsx                   # React entry point
├── index.html                      # HTML template
├── package.json                    # Dependencies
├── vite.config.js                 # Vite configuration
├── tailwind.config.js             # Tailwind configuration
└── postcss.config.js              # PostCSS configuration
```

## Setup Instructions

### Prerequisites

- Node.js 18+ and npm
- Backend server running on `http://localhost:8080`

### Installation

1. Navigate to the frontend directory:
```bash
cd frontend
```

2. Install dependencies:
```bash
npm install
```

3. Start the development server:
```bash
npm run dev
```

The app will be available at `http://localhost:3000`

### Build for Production

```bash
npm run build
```

This creates an optimized production build in the `dist/` folder.

### Preview Production Build

```bash
npm run preview
```

## API Integration

The frontend connects to the backend via Vite's proxy configuration:

- **Backend API**: `http://localhost:8080`
- **Frontend Dev Server**: `http://localhost:3000`
- All `/api/*` requests are proxied to the backend

### API Endpoints Used

- `POST /api/patients` - Create patient
- `POST /api/consultations/start` - Start consultation
- `POST /api/consultations/{id}/continue` - Continue conversation
- `GET /api/consultations/{id}` - Get consultation details
- `POST /api/emergency/check` - Check for emergencies
- `POST /api/medications/check` - Check drug interactions
- `GET /api/doctors/nearby` - Find nearby doctors
- `GET /api/reports/{id}` - Generate PDF report

## User Flow

1. **Home Page** → User views features and benefits
2. **Patient Registration** → User fills out profile (name, age, gender, location, medical history)
3. **Start Consultation** → Chat interface opens
4. **Symptom Description** → User describes symptoms in natural language
5. **AI Interaction** → Patient Interviewer agent asks clarifying questions
6. **Emergency Check** → System automatically detects critical symptoms
7. **Diagnosis** → Multi-agent system analyzes and provides diagnosis
8. **Treatment Plan** → Medications, lifestyle recommendations displayed
9. **Find Doctors** → Google Maps shows nearby specialists
10. **Download Report** → PDF report with complete consultation details

## Styling

The app uses a custom color scheme based on primary blue:

- **Primary**: Blue-600 (`#2563eb`)
- **Cards**: White with subtle shadows
- **Backgrounds**: Gray-50 for pages
- **Text**: Gray-900 for headings, Gray-600 for body

### Custom CSS Classes

Defined in `src/index.css`:

- `.btn-primary` - Primary button style
- `.btn-secondary` - Secondary button style
- `.input` - Form input style
- `.card` - Card container style

## Development Notes

- **Hot Module Replacement (HMR)** enabled via Vite
- **React Router** handles client-side routing
- **Axios interceptors** handle API errors globally
- **TailwindCSS** provides responsive design out of the box
- **Lucide React** icons used throughout

## Troubleshooting

### Port Already in Use

If port 3000 is busy:
```bash
npm run dev -- --port 3001
```

### API Connection Issues

Ensure the backend is running on `http://localhost:8080` before starting the frontend.

### Build Errors

Clear cache and reinstall:
```bash
rm -rf node_modules dist
npm install
npm run build
```

## Future Enhancements

- [ ] Multi-language switching UI
- [ ] Voice input for symptoms
- [ ] Real-time notifications
- [ ] Patient dashboard with history
- [ ] Video consultation integration
- [ ] Dark mode support
- [ ] Mobile app (React Native)

## License

Part of the MediChain AI project.
