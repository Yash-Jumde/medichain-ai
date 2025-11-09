import { AlertTriangle, Phone, MapPin } from 'lucide-react';

export default function EmergencyAlert({ emergencyInfo }) {
  return (
    <div className="bg-red-50 border-2 border-red-500 rounded-lg p-6 mb-6 animate-pulse">
      <div className="flex items-start">
        <AlertTriangle className="h-8 w-8 text-red-600 mr-4 flex-shrink-0" />
        <div className="flex-1">
          <h2 className="text-2xl font-bold text-red-900 mb-2">
            ⚠️ EMERGENCY DETECTED
          </h2>
          <p className="text-red-800 font-semibold mb-4">
            {emergencyInfo.message || 'Critical symptoms detected. Immediate medical attention required.'}
          </p>

          {/* Critical Symptoms */}
          {emergencyInfo.critical_symptoms && emergencyInfo.critical_symptoms.length > 0 && (
            <div className="mb-4">
              <h3 className="font-semibold text-red-900 mb-2">Critical Symptoms:</h3>
              <ul className="space-y-1">
                {emergencyInfo.critical_symptoms.map((symptom, index) => (
                  <li key={index} className="text-red-800 flex items-start">
                    <span className="mr-2">•</span>
                    <span>{symptom}</span>
                  </li>
                ))}
              </ul>
            </div>
          )}

          {/* Emergency Numbers */}
          {emergencyInfo.emergency_numbers && (
            <div className="bg-white rounded-lg p-4 mb-4">
              <h3 className="font-semibold text-red-900 mb-2 flex items-center">
                <Phone className="h-5 w-5 mr-2" />
                Emergency Contact Numbers:
              </h3>
              <div className="space-y-2">
                {Object.entries(emergencyInfo.emergency_numbers).map(([country, number]) => (
                  <div key={country} className="flex items-center justify-between">
                    <span className="text-gray-700">{country}:</span>
                    <a
                      href={`tel:${number.split(' or ')[0]}`}
                      className="text-red-600 font-bold text-lg hover:underline"
                    >
                      {number}
                    </a>
                  </div>
                ))}
              </div>
            </div>
          )}

          {/* Nearest Hospital */}
          {emergencyInfo.nearest_hospital && (
            <div className="bg-white rounded-lg p-4">
              <h3 className="font-semibold text-red-900 mb-2 flex items-center">
                <MapPin className="h-5 w-5 mr-2" />
                Nearest Hospital:
              </h3>
              <p className="text-gray-800">{emergencyInfo.nearest_hospital}</p>
            </div>
          )}

          {/* Instructions */}
          {emergencyInfo.instructions && emergencyInfo.instructions.length > 0 && (
            <div className="mt-4">
              <h3 className="font-semibold text-red-900 mb-2">Immediate Actions:</h3>
              <ol className="space-y-2">
                {emergencyInfo.instructions.map((instruction, index) => (
                  <li key={index} className="text-red-800 flex items-start">
                    <span className="font-bold mr-2">{index + 1}.</span>
                    <span>{instruction}</span>
                  </li>
                ))}
              </ol>
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
