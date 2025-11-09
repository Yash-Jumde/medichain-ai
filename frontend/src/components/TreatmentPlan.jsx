import { Pill, Clock, AlertCircle, CheckCircle } from 'lucide-react';

export default function TreatmentPlan({ treatment }) {
  return (
    <div className="bg-white rounded-lg shadow-md p-6">
      <h3 className="text-xl font-semibold text-gray-900 mb-4">Treatment Plan</h3>

      {/* Medications */}
      {treatment.medications && treatment.medications.length > 0 && (
        <div className="mb-4">
          <h4 className="font-semibold text-gray-800 mb-3 flex items-center">
            <Pill className="h-5 w-5 mr-2 text-primary-600" />
            Prescribed Medications
          </h4>
          <div className="space-y-3">
            {treatment.medications.map((med, index) => {
              // Handle both string and object formats
              const isString = typeof med === 'string';
              const medName = isString ? med : med.name;
              const medDosage = isString ? null : med.dosage;
              const medFrequency = isString ? null : med.frequency;
              const medDuration = isString ? null : med.duration;
              const medInstructions = isString ? null : med.instructions;

              return (
                <div key={index} className="bg-gray-50 rounded-lg p-4 border border-gray-200">
                  <div className="flex justify-between items-start mb-2">
                    <h5 className="font-semibold text-gray-900">{medName}</h5>
                    {medDuration && (
                      <span className="text-sm text-gray-600 flex items-center">
                        <Clock className="h-4 w-4 mr-1" />
                        {medDuration}
                      </span>
                    )}
                  </div>
                  
                  {medDosage && (
                    <p className="text-sm text-gray-700 mb-1">
                      <strong>Dosage:</strong> {medDosage}
                    </p>
                  )}
                  
                  {medFrequency && (
                    <p className="text-sm text-gray-700 mb-1">
                      <strong>Frequency:</strong> {medFrequency}
                    </p>
                  )}
                  
                  {medInstructions && (
                    <p className="text-sm text-gray-600 mt-2 italic">
                      {medInstructions}
                    </p>
                  )}
                </div>
              );
            })}
          </div>
        </div>
      )}

      {/* Lifestyle Recommendations */}
      {treatment.lifestyle_recommendations && treatment.lifestyle_recommendations.length > 0 && (
        <div className="mb-4">
          <h4 className="font-semibold text-gray-800 mb-2 flex items-center">
            <CheckCircle className="h-5 w-5 mr-2 text-green-600" />
            Lifestyle Recommendations
          </h4>
          <ul className="space-y-2">
            {treatment.lifestyle_recommendations.map((rec, index) => (
              <li key={index} className="text-sm text-gray-700 flex items-start">
                <span className="text-green-600 mr-2">✓</span>
                <span>{rec}</span>
              </li>
            ))}
          </ul>
        </div>
      )}

      {/* Follow-up Care */}
      {treatment.follow_up && (
        <div className="mb-4">
          <h4 className="font-semibold text-gray-800 mb-2">Follow-up Care</h4>
          {typeof treatment.follow_up === 'string' ? (
            <p className="text-sm text-gray-700">{treatment.follow_up}</p>
          ) : (
            <div className="text-sm text-gray-700">
              {treatment.follow_up.recommended_timeframe && (
                <p><strong>Recommended Timeframe:</strong> {treatment.follow_up.recommended_timeframe}</p>
              )}
              {treatment.follow_up.what_to_monitor && (
                <p><strong>What to Monitor:</strong> {treatment.follow_up.what_to_monitor}</p>
              )}
              {treatment.follow_up.when_to_return && (
                <p><strong>When to Return:</strong> {treatment.follow_up.when_to_return}</p>
              )}
            </div>
          )}
        </div>
      )}

      {/* Dietary Recommendations */}
      {treatment.dietary_recommendations && treatment.dietary_recommendations.length > 0 && (
        <div className="mb-4">
          <h4 className="font-semibold text-gray-800 mb-2">Dietary Recommendations</h4>
          <ul className="space-y-1">
            {treatment.dietary_recommendations.map((diet, index) => (
              <li key={index} className="text-sm text-gray-700 flex items-start">
                <span className="mr-2">•</span>
                <span>{diet}</span>
              </li>
            ))}
          </ul>
        </div>
      )}

      {/* When to Seek Help */}
      {treatment.when_to_seek_help && treatment.when_to_seek_help.length > 0 && (
        <div className="bg-yellow-50 border border-yellow-200 rounded-lg p-4">
          <h4 className="font-semibold text-gray-800 mb-2 flex items-center">
            <AlertCircle className="h-5 w-5 mr-2 text-yellow-600" />
            When to Seek Medical Help
          </h4>
          <ul className="space-y-1">
            {treatment.when_to_seek_help.map((warning, index) => (
              <li key={index} className="text-sm text-gray-700 flex items-start">
                <span className="mr-2">⚠️</span>
                <span>{warning}</span>
              </li>
            ))}
          </ul>
        </div>
      )}

      {/* Expected Duration */}
      {treatment.expected_recovery_time && (
        <div className="mt-4 text-sm text-gray-600">
          <strong>Expected Recovery Time:</strong> {treatment.expected_recovery_time}
        </div>
      )}
    </div>
  );
}
