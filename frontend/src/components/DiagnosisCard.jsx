import { AlertTriangle, CheckCircle, XCircle } from 'lucide-react';

export default function DiagnosisCard({ diagnosis }) {
  if (!diagnosis) return null;
  
  // Handle both string and object formats for primary_diagnosis
  const primaryDiagnosis = typeof diagnosis.primary_diagnosis === 'string' 
    ? diagnosis.primary_diagnosis 
    : diagnosis.primary_diagnosis?.diagnosis || 'Unknown';
  
  const confidence = typeof diagnosis.confidence === 'number'
    ? diagnosis.confidence
    : diagnosis.primary_diagnosis?.confidence || 0.5;
  
  const getConfidenceColor = (conf) => {
    if (conf >= 0.8) return 'text-green-600';
    if (conf >= 0.6) return 'text-yellow-600';
    return 'text-orange-600';
  };

  const getConfidenceLabel = (conf) => {
    if (conf >= 0.8) return 'High Confidence';
    if (conf >= 0.6) return 'Moderate Confidence';
    return 'Low Confidence';
  };

  return (
    <div className="bg-white rounded-lg shadow-md p-6">
      <div className="flex items-start justify-between mb-4">
        <h3 className="text-xl font-semibold text-gray-900">Diagnosis</h3>
        {diagnosis.severity && (
          <span
            className={`px-3 py-1 rounded-full text-sm font-medium ${
              diagnosis.severity === 'critical'
                ? 'bg-red-100 text-red-800'
                : diagnosis.severity === 'high'
                ? 'bg-orange-100 text-orange-800'
                : diagnosis.severity === 'moderate'
                ? 'bg-yellow-100 text-yellow-800'
                : 'bg-green-100 text-green-800'
            }`}
          >
            {diagnosis.severity.charAt(0).toUpperCase() + diagnosis.severity.slice(1)}
          </span>
        )}
      </div>

      {/* Primary Diagnosis */}
      <div className="mb-4">
        <div className="flex items-center justify-between mb-2">
          <h4 className="font-semibold text-lg text-gray-900">
            {primaryDiagnosis}
          </h4>
          <span className={`text-sm font-medium ${getConfidenceColor(confidence)}`}>
            {getConfidenceLabel(confidence)} ({(confidence * 100).toFixed(0)}%)
          </span>
        </div>
        
        {diagnosis.description && (
          <p className="text-gray-700 text-sm mb-3">{diagnosis.description}</p>
        )}

        {/* Confidence Bar */}
        <div className="w-full bg-gray-200 rounded-full h-2">
          <div
            className={`h-2 rounded-full ${
              confidence >= 0.8
                ? 'bg-green-600'
                : confidence >= 0.6
                ? 'bg-yellow-600'
                : 'bg-orange-600'
            }`}
            style={{ width: `${confidence * 100}%` }}
          />
        </div>
      </div>

      {/* Differential Diagnoses */}
      {diagnosis.differential_diagnoses && diagnosis.differential_diagnoses.length > 0 && (
        <div className="mb-4">
          <h5 className="font-semibold text-sm text-gray-700 mb-2">
            Differential Diagnoses:
          </h5>
          <ul className="space-y-1">
            {diagnosis.differential_diagnoses.map((diff, index) => {
              // Handle both string and object formats
              const diagnosisText = typeof diff === 'string' ? diff : diff.diagnosis || JSON.stringify(diff);
              return (
                <li key={index} className="text-sm text-gray-600 flex items-start">
                  <span className="mr-2">•</span>
                  <span>{diagnosisText}</span>
                </li>
              );
            })}
          </ul>
        </div>
      )}

      {/* Risk Factors */}
      {diagnosis.risk_factors && diagnosis.risk_factors.length > 0 && (
        <div className="mb-4">
          <h5 className="font-semibold text-sm text-gray-700 mb-2 flex items-center">
            <AlertTriangle className="h-4 w-4 mr-1 text-orange-500" />
            Risk Factors:
          </h5>
          <ul className="space-y-1">
            {diagnosis.risk_factors.map((factor, index) => (
              <li key={index} className="text-sm text-gray-600 flex items-start">
                <span className="mr-2">•</span>
                <span>{factor}</span>
              </li>
            ))}
          </ul>
        </div>
      )}

      {/* Recommended Actions */}
      {diagnosis.recommended_actions && diagnosis.recommended_actions.length > 0 && (
        <div>
          <h5 className="font-semibold text-sm text-gray-700 mb-2 flex items-center">
            <CheckCircle className="h-4 w-4 mr-1 text-green-500" />
            Recommended Actions:
          </h5>
          <ul className="space-y-1">
            {diagnosis.recommended_actions.map((action, index) => (
              <li key={index} className="text-sm text-gray-600 flex items-start">
                <span className="mr-2">•</span>
                <span>{action}</span>
              </li>
            ))}
          </ul>
        </div>
      )}
    </div>
  );
}
