import { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import ChatInterface from '../components/ChatInterface';
import DiagnosisCard from '../components/DiagnosisCard';
import EmergencyAlert from '../components/EmergencyAlert';
import DoctorList from '../components/DoctorList';
import TreatmentPlan from '../components/TreatmentPlan';
import { consultationAPI, reportAPI } from '../services/api';
import { Download, RefreshCw, CheckCircle, User } from 'lucide-react';

export default function Consultation({ patient, onBack }) {
  const navigate = useNavigate();
  const [consultation, setConsultation] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');
  const [downloadingPDF, setDownloadingPDF] = useState(false);

  useEffect(() => {
    if (!patient) {
      navigate('/register');
    }
  }, [patient, navigate]);

  const startNewConsultation = () => {
    // Simply reset consultation to null - no API call needed
    // The next user message will start a new consultation
    setConsultation(null);
    setError('');
  };

  const handleDownloadPDF = async () => {
    if (!consultation?.consultation_id) return;
    
    setDownloadingPDF(true);
    try {
      const blob = await reportAPI.generate(consultation.consultation_id);
      const url = window.URL.createObjectURL(blob);
      const a = document.createElement('a');
      a.href = url;
      a.download = `medical-report-${consultation.consultation_id}.pdf`;
      document.body.appendChild(a);
      a.click();
      window.URL.revokeObjectURL(url);
      document.body.removeChild(a);
    } catch (err) {
      console.error('PDF download error:', err);
      alert('Failed to download PDF report. Please ensure the consultation is complete.');
    } finally {
      setDownloadingPDF(false);
    }
  };

  if (!patient) {
    return null;
  }

  const isEmergency = consultation?.status === 'emergency';
  const isCompleted = consultation?.status === 'completed';

  return (
    <div className="min-h-screen bg-gray-50 py-8">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        {/* Patient Info Header */}
        <div className="bg-white rounded-lg shadow-md p-6 mb-6">
          <div className="flex justify-between items-start">
            <div>
              <h1 className="text-2xl font-bold text-gray-900 mb-2">
                Medical Consultation
              </h1>
              <div className="text-gray-600">
                <p><strong>Patient:</strong> {patient.name}</p>
                <p><strong>Age:</strong> {patient.age} | <strong>Gender:</strong> {patient.gender}</p>
                <p><strong>Location:</strong> {patient.location}</p>
              </div>
            </div>
            <button
              onClick={startNewConsultation}
              disabled={loading}
              className="btn-primary flex items-center"
            >
              <RefreshCw className={`h-4 w-4 mr-2 ${loading ? 'animate-spin' : ''}`} />
              New Consultation
            </button>
          </div>
        </div>

        {error && (
          <div className="bg-red-50 border border-red-200 text-red-700 px-4 py-3 rounded-lg mb-6">
            {error}
          </div>
        )}

        {/* Emergency Alert */}
        {isEmergency && consultation.emergency_info && (
          <EmergencyAlert emergencyInfo={consultation.emergency_info} />
        )}

        {/* Chat Interface - Full Width */}
        <div className="mb-8">
          <ChatInterface
            consultation={consultation}
            setConsultation={setConsultation}
            patientId={patient.patient_id}
          />
        </div>

        {/* Results Dashboard - Grid Layout */}
        {isCompleted && (
          <div className="space-y-8">
            {/* Status Info */}
            <div className="text-center">
              <div className="inline-flex items-center bg-green-50 border border-green-200 text-green-700 px-6 py-3 rounded-lg">
                <CheckCircle className="h-5 w-5 mr-2" />
                <span className="font-semibold">Consultation Completed</span>
              </div>
            </div>

            {/* Top Row - Diagnosis and Treatment */}
            <div className="grid lg:grid-cols-2 gap-6">
              {/* Diagnosis Card */}
              {consultation.diagnosis && (
                <DiagnosisCard diagnosis={consultation.diagnosis} />
              )}

              {/* Treatment Plan */}
              {consultation.treatment && (
                <TreatmentPlan treatment={consultation.treatment} />
              )}
            </div>

            {/* Second Row - Specialist Referral (if exists) */}
            {consultation.specialist_referral && (
              <div className="bg-white rounded-lg shadow-md p-6">
                <h3 className="text-xl font-semibold text-gray-900 mb-4 flex items-center">
                  <User className="h-6 w-6 mr-2 text-primary-600" />
                  Specialist Referral
                </h3>
                <div className="grid md:grid-cols-2 gap-4">
                  <div>
                    <p className="text-gray-700 mb-2">
                      <strong>Specialty:</strong> {consultation.specialist_referral.specialist_type || 'general_physician'}
                    </p>
                    {consultation.specialist_referral.diagnosis && (
                      <p className="text-gray-700 mb-2">
                        <strong>For:</strong> {consultation.specialist_referral.diagnosis}
                      </p>
                    )}
                    {consultation.specialist_referral.urgency && (
                      <p className="text-gray-700 mb-2">
                        <strong>Urgency:</strong> 
                        <span className={`ml-2 px-2 py-1 rounded text-sm font-medium ${
                          consultation.specialist_referral.urgency === 'urgent' 
                            ? 'bg-red-100 text-red-800'
                            : consultation.specialist_referral.urgency === 'soon'
                            ? 'bg-yellow-100 text-yellow-800'
                            : 'bg-green-100 text-green-800'
                        }`}>
                          {consultation.specialist_referral.urgency}
                        </span>
                      </p>
                    )}
                  </div>
                  <div>
                    {consultation.specialist_referral.recommendation && (
                      <p className="text-gray-600 text-sm mb-3">
                        {consultation.specialist_referral.recommendation}
                      </p>
                    )}
                    {consultation.specialist_referral.next_steps && (
                      <div>
                        <p className="font-semibold text-gray-900 mb-2">Next Steps:</p>
                        <ul className="list-disc list-inside text-sm text-gray-600 space-y-1">
                          {consultation.specialist_referral.next_steps.map((step, idx) => (
                            <li key={idx}>{step}</li>
                          ))}
                        </ul>
                      </div>
                    )}
                  </div>
                </div>
              </div>
            )}

            {/* Third Row - Doctor Finder */}
            <DoctorList
              location={patient.location}
              specialty={
                consultation.specialist_referral?.specialist_type || 
                'general_physician'
              }
            />

            {/* PDF Download Button */}
            <div className="flex justify-center">
              <button
                onClick={handleDownloadPDF}
                disabled={downloadingPDF}
                className="btn-primary px-8 py-3 text-lg flex items-center justify-center shadow-lg"
              >
                <Download className={`h-5 w-5 mr-2 ${downloadingPDF ? 'animate-pulse' : ''}`} />
                {downloadingPDF ? 'Generating PDF...' : 'Download Complete Medical Report'}
              </button>
            </div>
          </div>
        )}

        {/* Status Info - In Progress */}
        {consultation && !isCompleted && !isEmergency && (
          <div className="bg-blue-50 border border-blue-200 text-blue-700 px-6 py-4 rounded-lg text-center">
            <p className="font-semibold mb-1">Consultation in Progress</p>
            <p>Answer the questions above to receive your diagnosis and treatment plan.</p>
          </div>
        )}
      </div>
    </div>
  );
}
