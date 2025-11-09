import { useState } from 'react';
import { doctorAPI } from '../services/api';
import { MapPin, Star, Phone, Navigation, Loader2 } from 'lucide-react';

export default function DoctorList({ location, specialty }) {
  const [doctors, setDoctors] = useState([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');
  const [searched, setSearched] = useState(false);
  const [customLocation, setCustomLocation] = useState('');

  const searchDoctors = async () => {
    // Use custom location if provided, otherwise use prop location
    const searchLocation = customLocation || location;
    
    if (!searchLocation || searchLocation.trim() === '') {
      setError('Please enter a location to search for doctors');
      return;
    }

    setLoading(true);
    setError('');
    try {
      const response = await doctorAPI.findNearby(searchLocation, specialty);
      setDoctors(response.doctors || []);
      setSearched(true);
    } catch (err) {
      setError(err.response?.data?.detail || 'Failed to find doctors');
      console.error('Doctor search error:', err);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="bg-white rounded-lg shadow-md p-6">
      <h3 className="text-xl font-semibold text-gray-900 mb-4 flex items-center">
        <MapPin className="h-6 w-6 mr-2 text-primary-600" />
        Find Nearby Specialists
      </h3>

      {!searched ? (
        <div className="space-y-4">
          {/* Location Input */}
          {(!location || location.trim() === '') && (
            <div>
              <label htmlFor="location-input" className="block text-sm font-medium text-gray-700 mb-2">
                Enter Your Location
              </label>
              <input
                id="location-input"
                type="text"
                value={customLocation}
                onChange={(e) => setCustomLocation(e.target.value)}
                placeholder="e.g., New York, NY or 10001"
                className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-primary-500 focus:border-transparent"
              />
            </div>
          )}

          <div className="text-center py-4">
            <p className="text-gray-600 mb-4">
              Search for {specialty || 'specialists'} near {location || customLocation || 'your location'}
            </p>
            <button
              onClick={searchDoctors}
              disabled={loading || (!location && !customLocation)}
              className="btn-primary flex items-center justify-center mx-auto disabled:opacity-50 disabled:cursor-not-allowed"
            >
              {loading ? (
                <>
                  <Loader2 className="animate-spin h-5 w-5 mr-2" />
                  Searching...
                </>
              ) : (
                <>
                  <Navigation className="h-5 w-5 mr-2" />
                  Find Doctors
                </>
              )}
            </button>
          </div>

          {error && (
            <div className="bg-red-50 border border-red-200 text-red-700 px-4 py-3 rounded-lg text-sm">
              {error}
            </div>
          )}
        </div>
      ) : (
        <>
          {error && (
            <div className="bg-red-50 border border-red-200 text-red-700 px-4 py-3 rounded-lg mb-4 text-sm">
              {error}
            </div>
          )}

          {doctors.length === 0 ? (
            <div className="text-center py-4 text-gray-500">
              <p>No doctors found in your area.</p>
              <button
                onClick={searchDoctors}
                className="text-primary-600 hover:underline mt-2 text-sm"
              >
                Try Again
              </button>
            </div>
          ) : (
            <div className="space-y-4">
              <p className="text-sm text-gray-600 mb-4">
                Found {doctors.length} {specialty || 'specialist'}(s) near you
              </p>

              {doctors.map((doctor, index) => (
                <div key={index} className="border border-gray-200 rounded-lg p-4 hover:shadow-md transition-shadow">
                  <div className="flex justify-between items-start mb-2">
                    <h4 className="font-semibold text-gray-900">{doctor.name}</h4>
                    {doctor.rating && (
                      <div className="flex items-center text-yellow-500">
                        <Star className="h-4 w-4 fill-current" />
                        <span className="ml-1 text-sm text-gray-700">{doctor.rating}</span>
                        {doctor.user_ratings_total && (
                          <span className="ml-1 text-xs text-gray-500">
                            ({doctor.user_ratings_total})
                          </span>
                        )}
                      </div>
                    )}
                  </div>

                  {doctor.address && (
                    <p className="text-sm text-gray-600 flex items-start mb-2">
                      <MapPin className="h-4 w-4 mr-1 mt-0.5 flex-shrink-0" />
                      <span>{doctor.address}</span>
                    </p>
                  )}

                  {doctor.phone && (
                    <p className="text-sm text-gray-600 flex items-center mb-2">
                      <Phone className="h-4 w-4 mr-1" />
                      <a href={`tel:${doctor.phone}`} className="text-primary-600 hover:underline">
                        {doctor.phone}
                      </a>
                    </p>
                  )}

                  {doctor.distance && (
                    <p className="text-xs text-gray-500 mt-2">
                      {doctor.distance} away
                    </p>
                  )}

                  {doctor.opening_hours && (
                    <div className="mt-2">
                      <span
                        className={`text-xs font-medium px-2 py-1 rounded ${
                          doctor.opening_hours.open_now
                            ? 'bg-green-100 text-green-800'
                            : 'bg-red-100 text-red-800'
                        }`}
                      >
                        {doctor.opening_hours.open_now ? 'Open Now' : 'Closed'}
                      </span>
                    </div>
                  )}

                  {doctor.place_id && (
                    <a
                      href={`https://www.google.com/maps/place/?q=place_id:${doctor.place_id}`}
                      target="_blank"
                      rel="noopener noreferrer"
                      className="text-primary-600 hover:underline text-sm mt-2 inline-block"
                    >
                      View on Google Maps →
                    </a>
                  )}
                </div>
              ))}

              <button
                onClick={searchDoctors}
                disabled={loading}
                className="text-primary-600 hover:underline text-sm w-full text-center pt-2"
              >
                Refresh Results
              </button>
            </div>
          )}
        </>
      )}
    </div>
  );
}
