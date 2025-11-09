import { useState, useEffect } from 'react';
import { BrowserRouter as Router, Routes, Route, Link, useNavigate } from 'react-router-dom';
import { Activity, LogOut, History } from 'lucide-react';
import { authAPI } from './services/api';
import Home from './pages/Home';
import Login from './pages/Login';
import PatientRegistration from './pages/PatientRegistration';
import Consultation from './pages/Consultation';
import PatientHistory from './pages/PatientHistory';
import './App.css';

function App() {
  const [currentPatient, setCurrentPatient] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    // Check if user is logged in on mount
    const checkAuth = async () => {
      if (authAPI.isAuthenticated()) {
        try {
          const response = await authAPI.getCurrentUser();
          if (response.success) {
            setCurrentPatient(response.patient);
          }
        } catch (err) {
          console.error('Auth check failed:', err);
          authAPI.logout();
        }
      }
      setLoading(false);
    };

    checkAuth();
  }, []);

  const handleLogin = (patient) => {
    setCurrentPatient(patient);
  };

  const handleLogout = () => {
    authAPI.logout();
    setCurrentPatient(null);
  };

  if (loading) {
    return (
      <div className="min-h-screen bg-gray-50 flex items-center justify-center">
        <div className="text-center">
          <Activity className="h-12 w-12 text-primary-600 animate-pulse mx-auto mb-4" />
          <p className="text-gray-600">Loading...</p>
        </div>
      </div>
    );
  }

  return (
    <Router>
      <div className="min-h-screen bg-gray-50">
        {/* Navigation */}
        <nav className="bg-white shadow-sm">
          <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
            <div className="flex justify-between h-16 items-center">
              <Link to="/" className="flex items-center space-x-2">
                <Activity className="h-8 w-8 text-primary-600" />
                <span className="text-2xl font-bold text-gray-900">
                  MediChain AI
                </span>
              </Link>
              
              <div className="flex items-center space-x-4">
                {currentPatient && (
                  <>
                    <span className="text-sm text-gray-600">
                      Welcome, {currentPatient.name}
                    </span>
                    <Link to="/history" className="text-gray-600 hover:text-primary-600 flex items-center">
                      <History className="h-4 w-4 mr-1" />
                      History
                    </Link>
                    <button 
                      onClick={handleLogout}
                      className="text-gray-600 hover:text-primary-600 flex items-center"
                    >
                      <LogOut className="h-4 w-4 mr-1" />
                      Logout
                    </button>
                  </>
                )}
                {!currentPatient && (
                  <Link to="/" className="text-gray-600 hover:text-primary-600">
                    Home
                  </Link>
                )}
                {currentPatient ? (
                  <Link to="/consultation" className="btn-primary">
                    Start Consultation
                  </Link>
                ) : (
                  <>
                    <Link to="/login" className="text-gray-600 hover:text-primary-600">
                      Sign In
                    </Link>
                    <Link to="/register" className="btn-primary">
                      Get Started
                    </Link>
                  </>
                )}
              </div>
            </div>
          </div>
        </nav>

        {/* Main Content */}
        <main>
          <Routes>
            <Route path="/" element={<Home />} />
            <Route 
              path="/login" 
              element={<Login onLogin={handleLogin} />} 
            />
            <Route 
              path="/register" 
              element={
                <PatientRegistration 
                  onPatientCreated={handleLogin} 
                />
              } 
            />
            <Route 
              path="/consultation" 
              element={
                <Consultation 
                  patient={currentPatient}
                  onBack={handleLogout}
                />
              } 
            />
            <Route 
              path="/history" 
              element={
                <PatientHistory 
                  patient={currentPatient}
                />
              } 
            />
          </Routes>
        </main>

        {/* Footer */}
        <footer className="bg-white border-t mt-12">
          <div className="max-w-7xl mx-auto py-6 px-4 sm:px-6 lg:px-8">
            <p className="text-center text-gray-500 text-sm">
              © 2025 MediChain AI. This is an AI-powered consultation system for informational purposes only.
              Not a substitute for professional medical advice.
            </p>
          </div>
        </footer>
      </div>
    </Router>
  );
}

export default App;
