import { Link } from 'react-router-dom';
import { Activity, MessageCircle, FileText, MapPin, Shield, Globe } from 'lucide-react';

export default function Home() {
  const features = [
    {
      icon: <MessageCircle className="h-8 w-8" />,
      title: 'AI-Powered Consultation',
      description: 'Chat with our intelligent medical assistant that asks relevant questions and provides guidance.'
    },
    {
      icon: <Shield className="h-8 w-8" />,
      title: 'Emergency Detection',
      description: 'Automatic detection of critical symptoms with immediate emergency guidance.'
    },
    {
      icon: <Activity className="h-8 w-8" />,
      title: 'Multi-Agent Diagnosis',
      description: '5 specialized AI agents work together to analyze your symptoms and provide diagnosis.'
    },
    {
      icon: <FileText className="h-8 w-8" />,
      title: 'PDF Health Reports',
      description: 'Get downloadable PDF reports with diagnosis, treatment plans, and recommendations.'
    },
    {
      icon: <MapPin className="h-8 w-8" />,
      title: 'Find Nearby Doctors',
      description: 'Locate specialists in your area based on your diagnosis and location.'
    },
    {
      icon: <Globe className="h-8 w-8" />,
      title: 'Multi-Language Support',
      description: 'Available in English, Spanish, Hindi, French, and Arabic.'
    }
  ];

  return (
    <div className="min-h-screen">
      {/* Hero Section */}
      <div className="bg-gradient-to-br from-primary-600 to-primary-800 text-white">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-24">
          <div className="text-center">
            <h1 className="text-5xl font-bold mb-6">
              Your AI Medical Assistant
            </h1>
            <p className="text-xl mb-8 text-primary-100 max-w-3xl mx-auto">
              Get instant medical guidance powered by advanced AI technology. 
              MediChain AI uses multiple specialized agents to analyze your symptoms, 
              provide diagnosis, and recommend treatment options.
            </p>
            <div className="flex justify-center gap-4">
              <Link to="/register" className="bg-white text-primary-600 hover:bg-gray-100 px-8 py-3 rounded-lg font-semibold text-lg transition-colors">
                Start Consultation
              </Link>
              <a href="#features" className="border-2 border-white hover:bg-white hover:text-primary-600 px-8 py-3 rounded-lg font-semibold text-lg transition-colors">
                Learn More
              </a>
            </div>
          </div>
        </div>
      </div>

      {/* Features Section */}
      <div id="features" className="py-16 bg-white">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="text-center mb-12">
            <h2 className="text-3xl font-bold text-gray-900 mb-4">
              Advanced AI-Powered Healthcare
            </h2>
            <p className="text-lg text-gray-600 max-w-2xl mx-auto">
              Our multi-agent system combines medical knowledge, emergency detection, 
              and treatment recommendations to provide comprehensive health guidance.
            </p>
          </div>

          <div className="grid md:grid-cols-2 lg:grid-cols-3 gap-8">
            {features.map((feature, index) => (
              <div key={index} className="card hover:shadow-lg transition-shadow">
                <div className="text-primary-600 mb-4">
                  {feature.icon}
                </div>
                <h3 className="text-xl font-semibold text-gray-900 mb-2">
                  {feature.title}
                </h3>
                <p className="text-gray-600">
                  {feature.description}
                </p>
              </div>
            ))}
          </div>
        </div>
      </div>

      {/* How It Works */}
      <div className="py-16 bg-gray-50">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="text-center mb-12">
            <h2 className="text-3xl font-bold text-gray-900 mb-4">
              How It Works
            </h2>
          </div>

          <div className="grid md:grid-cols-4 gap-8">
            {[
              { step: '1', title: 'Register', desc: 'Create your patient profile' },
              { step: '2', title: 'Describe Symptoms', desc: 'Chat with our AI assistant' },
              { step: '3', title: 'Get Diagnosis', desc: 'Receive AI-powered analysis' },
              { step: '4', title: 'Follow Treatment', desc: 'Get treatment plan & find doctors' }
            ].map((item, index) => (
              <div key={index} className="text-center">
                <div className="bg-primary-600 text-white w-16 h-16 rounded-full flex items-center justify-center text-2xl font-bold mx-auto mb-4">
                  {item.step}
                </div>
                <h3 className="text-lg font-semibold text-gray-900 mb-2">
                  {item.title}
                </h3>
                <p className="text-gray-600">
                  {item.desc}
                </p>
              </div>
            ))}
          </div>
        </div>
      </div>

      {/* CTA Section */}
      <div className="py-16 bg-primary-600 text-white">
        <div className="max-w-4xl mx-auto px-4 sm:px-6 lg:px-8 text-center">
          <h2 className="text-3xl font-bold mb-4">
            Ready to Get Started?
          </h2>
          <p className="text-xl mb-8 text-primary-100">
            Experience the future of medical consultation with MediChain AI
          </p>
          <Link to="/register" className="bg-white text-primary-600 hover:bg-gray-100 px-8 py-3 rounded-lg font-semibold text-lg inline-block transition-colors">
            Begin Your Consultation
          </Link>
          
          <div className="mt-12 text-sm text-primary-200">
            <p>
               <strong>Medical Disclaimer:</strong> This AI system is for informational purposes only 
              and is not a substitute for professional medical advice, diagnosis, or treatment.
            </p>
          </div>
        </div>
      </div>
    </div>
  );
}
