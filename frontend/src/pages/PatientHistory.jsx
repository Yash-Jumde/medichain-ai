import { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import { patientAPI, consultationAPI, reportAPI } from '../services/api';
import { FileText, Calendar, User, Download, Eye, Loader2, AlertCircle } from 'lucide-react';

export default function PatientHistory({ patient }) {
  const navigate = useNavigate();
  const [history, setHistory] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  const [expandedItem, setExpandedItem] = useState(null);
  const [downloadingPDF, setDownloadingPDF] = useState(null);

  useEffect(() => {
    if (!patient) {
      navigate('/register');
      return;
    }

    const fetchHistory = async () => {
      try {
        setLoading(true);
        const response = await patientAPI.getHistory(patient.patient_id);
        setHistory(response.history || []);
      } catch (err) {
        console.error('Error fetching patient history:', err);
        setError(err.response?.data?.detail || 'Failed to load history');
      } finally {
        setLoading(false);
      }
    };

    fetchHistory();
  }, [patient, navigate]);

  const handleDownloadPDF = async (consultationId) => {
    setDownloadingPDF(consultationId);
    try {
      const blob = await reportAPI.generate(consultationId);
      const url = window.URL.createObjectURL(blob);
      const a = document.createElement('a');
      a.href = url;
      a.download = `medical-report-${consultationId}.pdf`;
      document.body.appendChild(a);
      a.click();
      window.URL.revokeObjectURL(url);
      document.body.removeChild(a);
    } catch (err) {
      console.error('PDF download error:', err);
      alert('Failed to download PDF report.');
    } finally {
      setDownloadingPDF(null);
    }
  };

  const toggleExpand = (id) => {
    setExpandedItem(expandedItem === id ? null : id);
  };

  if (!patient) {
    return null;
  }

  return (
    <div className="min-h-screen bg-gray-50 py-8">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        {/* Header */}
        <div className="bg-white rounded-lg shadow-md p-6 mb-6">
          <div className="flex items-center justify-between">
            <div>
              <h1 className="text-3xl font-bold text-gray-900 mb-2">
                Medical History
              </h1>
              <div className="flex items-center text-gray-600">
                <User className="h-5 w-5 mr-2" />
                <span className="font-medium">{patient.name}</span>
                <span className="mx-2">•</span>
                <span>{patient.age} years old</span>
                <span className="mx-2">•</span>
                <span className="capitalize">{patient.gender}</span>
              </div>
            </div>
          </div>
        </div>

        {error && (
          <div className="bg-red-50 border border-red-200 text-red-700 px-4 py-3 rounded-lg mb-6 flex items-center">
            <AlertCircle className="h-5 w-5 mr-2" />
            {error}
          </div>
        )}

        {/* Loading State */}
        {loading && (
          <div className="flex justify-center items-center py-12">
            <Loader2 className="h-8 w-8 animate-spin text-primary-600" />
            <span className="ml-3 text-gray-600">Loading history...</span>
          </div>
        )}

        {/* Empty State */}
        {!loading && history.length === 0 && (
          <div className="bg-white rounded-lg shadow-md p-12 text-center">
            <FileText className="h-16 w-16 text-gray-400 mx-auto mb-4" />
            <h3 className="text-xl font-semibold text-gray-900 mb-2">
              No Medical History Yet
            </h3>
            <p className="text-gray-600 mb-6">
              Start your first consultation to build your medical history.
            </p>
            <button
              onClick={() => navigate('/consultation')}
              className="btn-primary"
            >
              Start Consultation
            </button>
          </div>
        )}

        {/* History List */}
        {!loading && history.length > 0 && (
          <div className="space-y-4">
            {history.map((item) => (
              <div
                key={item.id}
                className="bg-white rounded-lg shadow-md overflow-hidden"
              >
                {/* History Item Header */}
                <div className="p-6">
                  <div className="flex items-start justify-between">
                    <div className="flex-1">
                      <div className="flex items-center mb-2">
                        <Calendar className="h-5 w-5 text-gray-400 mr-2" />
                        <span className="text-sm text-gray-600">
                          {item.created_at
                            ? new Date(item.created_at).toLocaleDateString('en-US', {
                                year: 'numeric',
                                month: 'long',
                                day: 'numeric',
                                hour: '2-digit',
                                minute: '2-digit',
                              })
                            : 'Unknown date'}
                        </span>
                      </div>
                      
                      {item.condition && (
                        <h3 className="text-lg font-semibold text-gray-900 mb-2">
                          {typeof item.condition === 'string' 
                            ? item.condition 
                            : item.condition.diagnosis || item.condition.primary_diagnosis || 'Medical Consultation'}
                        </h3>
                      )}
                      
                      {item.diagnosed_date && (
                        <p className="text-sm text-gray-600 mb-1">
                          <strong>Diagnosed:</strong> {item.diagnosed_date}
                        </p>
                      )}
                      
                      {item.notes && (
                        <p className="text-gray-700 line-clamp-2">
                          {typeof item.notes === 'string' ? item.notes : JSON.stringify(item.notes)}
                        </p>
                      )}
                    </div>

                    <div className="flex items-center space-x-2 ml-4">
                      <button
                        onClick={() => toggleExpand(item.id)}
                        className="btn-secondary text-sm flex items-center"
                      >
                        <Eye className="h-4 w-4 mr-1" />
                        {expandedItem === item.id ? 'Hide' : 'View'}
                      </button>
                      
                      {item.consultation_id && (
                        <button
                          onClick={() => handleDownloadPDF(item.consultation_id)}
                          disabled={downloadingPDF === item.consultation_id}
                          className="btn-primary text-sm flex items-center"
                        >
                          {downloadingPDF === item.consultation_id ? (
                            <Loader2 className="h-4 w-4 animate-spin mr-1" />
                          ) : (
                            <Download className="h-4 w-4 mr-1" />
                          )}
                          Report
                        </button>
                      )}
                    </div>
                  </div>

                  {/* Expanded Details */}
                  {expandedItem === item.id && (
                    <div className="mt-4 pt-4 border-t border-gray-200 space-y-3">
                      {item.notes && (
                        <div>
                          <h4 className="font-semibold text-gray-900 mb-1">Notes:</h4>
                          <p className="text-gray-700">
                            {typeof item.notes === 'string' ? item.notes : JSON.stringify(item.notes)}
                          </p>
                        </div>
                      )}
                      
                      {item.medications && item.medications.length > 0 && (
                        <div>
                          <h4 className="font-semibold text-gray-900 mb-1">Medications:</h4>
                          <ul className="list-disc list-inside text-gray-700 space-y-1">
                            {item.medications.map((med, idx) => (
                              <li key={idx}>
                                {typeof med === 'string' ? med : med.name || med.medication || JSON.stringify(med)}
                              </li>
                            ))}
                          </ul>
                        </div>
                      )}
                      
                      {item.diagnosis && (
                        <div>
                          <h4 className="font-semibold text-gray-900 mb-1">Diagnosis:</h4>
                          <p className="text-gray-700">
                            {typeof item.diagnosis === 'string' 
                              ? item.diagnosis 
                              : item.diagnosis.primary_diagnosis || item.diagnosis.diagnosis || JSON.stringify(item.diagnosis)}
                          </p>
                        </div>
                      )}
                      
                      {item.treatment && (
                        <div>
                          <h4 className="font-semibold text-gray-900 mb-1">Treatment:</h4>
                          <p className="text-gray-700">
                            {typeof item.treatment === 'string' 
                              ? item.treatment 
                              : item.treatment.recommendations || JSON.stringify(item.treatment)}
                          </p>
                        </div>
                      )}
                    </div>
                  )}
                </div>
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  );
}
