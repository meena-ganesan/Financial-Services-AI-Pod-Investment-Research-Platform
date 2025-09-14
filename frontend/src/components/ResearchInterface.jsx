import React, { useState } from 'react';

const ResearchInterface = () => {
  const [message, setMessage] = useState('');
  const [messages, setMessages] = useState([
    { id: 1, text: "Welcome! I'm your AI research assistant. Ask me about any investment opportunities, market analysis, or financial data.", isBot: true }
  ]);

  const handleSubmit = (e) => {
    e.preventDefault();
    if (message.trim()) {
      setMessages([...messages, { id: messages.length + 1, text: message, isBot: false }]);
      setMessage('');
    }
  };

  return (
    <div className="component research-component">
      <h2>🔍 AI-Powered Research Chat</h2>
      <div className="chat-container">
        <div className="messages">
          {messages.map(msg => (
            <div key={msg.id} className={`message ${msg.isBot ? 'bot' : 'user'}`}>
              <div className="message-content">
                {msg.text}
              </div>
            </div>
          ))}
        </div>
        <form onSubmit={handleSubmit} className="message-form">
          <input
            type="text"
            value={message}
            onChange={(e) => setMessage(e.target.value)}
            placeholder="Ask about market trends, stock analysis, or investment opportunities..."
            className="message-input"
          />
          <button type="submit" className="send-button">
            📤
          </button>
        </form>
      </div>
    </div>
  );
};

export default ResearchInterface;
