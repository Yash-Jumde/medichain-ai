import { useState, useEffect, useRef } from 'react';
import { consultationAPI } from '../services/api';
import { Send, Loader2, Bot, User } from 'lucide-react';

export default function ChatInterface({ consultation, setConsultation, patientId }) {
  const [message, setMessage] = useState('');
  const [messages, setMessages] = useState([]);
  const [loading, setLoading] = useState(false);
  const messagesEndRef = useRef(null);

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  };

  useEffect(() => {
    scrollToBottom();
  }, [messages]);

  useEffect(() => {
    if (consultation?.conversation) {
      setMessages(consultation.conversation);
    } else if (consultation === null) {
      // Reset messages when consultation is set to null (new consultation)
      setMessages([]);
    }
  }, [consultation]);

  const handleSend = async () => {
    if (!message.trim() || loading) return;

    const userMessage = message.trim();
    setMessage('');
    
    // Add user message immediately to UI
    const userMsgObj = {
      role: 'user',
      content: userMessage,
      timestamp: new Date().toISOString()
    };
    setMessages(prev => [...prev, userMsgObj]);
    
    setLoading(true);

    try {
      let response;
      
      if (!consultation) {
        // Start new consultation
        response = await consultationAPI.start(patientId, userMessage);
        if (response.consultation) {
          setConsultation(response.consultation);
          // Update messages from response
          if (response.consultation.conversation) {
            setMessages(response.consultation.conversation);
          }
        }
      } else {
        // Continue existing consultation
        response = await consultationAPI.continue(consultation.consultation_id, userMessage);
        if (response.consultation) {
          setConsultation(response.consultation);
          // Update messages from response
          if (response.consultation.conversation) {
            setMessages(response.consultation.conversation);
          }
        }
      }
    } catch (err) {
      console.error('Chat error:', err);
      // Add error message to existing messages
      setMessages(prev => [...prev, {
        role: 'assistant',
        content: 'Sorry, an error occurred. Please try again.',
        timestamp: new Date().toISOString()
      }]);
    } finally {
      setLoading(false);
    }
  };

  const handleKeyPress = (e) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      handleSend();
    }
  };

  const isDisabled = consultation?.status === 'emergency' || consultation?.status === 'completed';

  return (
    <div className="bg-white rounded-lg shadow-md flex flex-col" style={{ height: '500px' }}>
      {/* Chat Header */}
      <div className="bg-primary-600 text-white px-6 py-4 rounded-t-lg">
        <h2 className="text-xl font-semibold flex items-center">
          <Bot className="h-6 w-6 mr-2" />
          MediChain AI Assistant
        </h2>
        <p className="text-sm text-primary-100 mt-1">
          Describe your symptoms and answer questions to receive diagnosis
        </p>
      </div>

      {/* Messages Area */}
      <div className="flex-1 overflow-y-auto p-6 space-y-4">
        {messages.length === 0 && !consultation && (
          <div className="text-center text-gray-500 mt-8">
            <Bot className="h-16 w-16 mx-auto mb-4 text-gray-400" />
            <p className="text-lg font-medium mb-2">Welcome to MediChain AI</p>
            <p className="text-sm">Start by describing your symptoms or health concerns.</p>
          </div>
        )}

        {messages.map((msg, index) => {
          const isUser = msg.role === 'user' || msg.role === 'patient';
          return (
            <div
              key={index}
              className={`flex ${isUser ? 'justify-end' : 'justify-start'}`}
            >
              <div
                className={`flex max-w-[80%] ${
                  isUser ? 'flex-row-reverse' : 'flex-row'
                }`}
              >
                {/* Avatar */}
                <div
                  className={`flex-shrink-0 ${
                    isUser ? 'ml-3' : 'mr-3'
                  }`}
                >
                  <div
                    className={`w-8 h-8 rounded-full flex items-center justify-center ${
                      isUser
                        ? 'bg-primary-600 text-white'
                        : 'bg-gray-200 text-gray-600'
                    }`}
                  >
                    {isUser ? (
                      <User className="h-5 w-5" />
                    ) : (
                      <Bot className="h-5 w-5" />
                    )}
                  </div>
                </div>

                {/* Message Content */}
                <div
                  className={`rounded-lg px-4 py-3 ${
                    isUser
                      ? 'bg-primary-600 text-white'
                      : 'bg-gray-100 text-gray-900'
                  }`}
                >
                  <p className="whitespace-pre-wrap">{msg.content}</p>
                  {msg.timestamp && (
                    <p
                      className={`text-xs mt-1 ${
                        isUser ? 'text-primary-100' : 'text-gray-500'
                      }`}
                    >
                      {new Date(msg.timestamp).toLocaleTimeString()}
                    </p>
                  )}
                </div>
              </div>
            </div>
          );
        })}

        {loading && (
          <div className="flex justify-start">
            <div className="flex">
              <div className="w-8 h-8 rounded-full bg-gray-200 text-gray-600 flex items-center justify-center mr-3">
                <Bot className="h-5 w-5" />
              </div>
              <div className="bg-gray-100 rounded-lg px-4 py-3">
                <Loader2 className="h-5 w-5 animate-spin text-primary-600" />
              </div>
            </div>
          </div>
        )}

        <div ref={messagesEndRef} />
      </div>

      {/* Input Area */}
      <div className="border-t border-gray-200 p-4">
        {isDisabled ? (
          <div className="text-center text-gray-500 py-3">
            {consultation?.status === 'emergency' && (
              <p className="text-red-600 font-semibold">
                ⚠️ Emergency detected. Please seek immediate medical attention.
              </p>
            )}
            {consultation?.status === 'completed' && (
              <p className="text-green-600 font-semibold">
                ✓ Consultation completed. Review your diagnosis and treatment plan.
              </p>
            )}
          </div>
        ) : (
          <div className="flex space-x-3">
            <input
              type="text"
              value={message}
              onChange={(e) => setMessage(e.target.value)}
              onKeyPress={handleKeyPress}
              disabled={loading}
              placeholder="Type your message..."
              className="flex-1 input"
            />
            <button
              onClick={handleSend}
              disabled={loading || !message.trim()}
              className="btn-primary px-6 flex items-center"
            >
              {loading ? (
                <Loader2 className="h-5 w-5 animate-spin" />
              ) : (
                <>
                  <Send className="h-5 w-5 mr-2" />
                  Send
                </>
              )}
            </button>
          </div>
        )}
      </div>
    </div>
  );
}
