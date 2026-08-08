import React, { useState, useRef } from 'react';
import { useSelector, useDispatch } from 'react-redux';
import { Send, Paperclip, Loader2 } from 'lucide-react';
import { sendChatMessage, uploadComplaintPDF } from './store/complaintSlice'; // Adjust path if needed
import './App.css';

function App() {
  const dispatch = useDispatch();
  const fileInputRef = useRef(null);
  
  // Local state for chat input
  const [chatInput, setChatInput] = useState('');

  // Redux state
  const { 
    complaint_details, 
    risk_assessment, 
    chatMessages, 
    loading 
  } = useSelector((state) => state.complaint);

  const handleSendMessage = (e) => {
    e.preventDefault();
    if (!chatInput.trim() || loading) return;
    
    dispatch(sendChatMessage(chatInput));
    setChatInput('');
  };

  const handleFileUpload = (e) => {
    const file = e.target.files[0];
    if (file && file.type === 'application/pdf') {
      dispatch(uploadComplaintPDF(file));
    } else {
      alert('Please upload a valid PDF document.');
    }
    // Reset file input
    if (fileInputRef.current) {
      fileInputRef.current.value = '';
    }
  };

  return (
    <div className="app-container">
      {/* LEFT PANEL: Form */}
      <div className="left-panel">
        
        {/* Customer Complaint Form */}
        <div className="form-section">
          <h2>Log Customer Complaint</h2>
          <div className="form-grid">
            <div className="input-group full-width">
              <label>Product Name</label>
              <input type="text" readOnly value={complaint_details.product_name || ''} />
            </div>
            
            <div className="input-group">
              <label>Product Strength / Grade</label>
              <input type="text" readOnly value={complaint_details.product_strength || ''} />
            </div>
            
            <div className="input-group">
              <label>Batch / Lot Number</label>
              <input type="text" readOnly value={complaint_details.batch_number || ''} />
            </div>
            
            <div className="input-group">
              <label>Manufacturing Date</label>
              <input type="text" readOnly value={complaint_details.mfg_date || ''} />
            </div>
            
            <div className="input-group">
              <label>Expiry Date</label>
              <input type="text" readOnly value={complaint_details.exp_date || ''} />
            </div>
            
            <div className="input-group full-width">
              <label>Affected Quantity</label>
              <input type="text" readOnly value={complaint_details.affected_quantity || ''} />
            </div>
            
            <div className="input-group full-width">
              <label>Complaint Description</label>
              <textarea readOnly rows="4" value={complaint_details.complaint_description || ''} />
            </div>
          </div>
        </div>

        {/* Risk Assessment Form */}
        <div className="form-section">
          <h2>AI Copilot Risk Assessment</h2>
          <div className="form-grid">
            <div className="input-group">
              <label>Severity Classification</label>
              <input type="text" readOnly value={risk_assessment.severity || ''} />
            </div>
            
            <div className="input-group">
              <label>Next Action Recommendation</label>
              <input type="text" readOnly value={risk_assessment.next_action || ''} />
            </div>
            
            <div className="input-group full-width">
              <label>Risk Details & Reasoning</label>
              <textarea readOnly rows="3" value={risk_assessment.risk_details || ''} />
            </div>
          </div>
        </div>
        
      </div>

      {/* RIGHT PANEL: AI Copilot */}
      <div className="right-panel">
        <div className="chat-header">
          <h2>Copilot</h2>
        </div>
        
        <div className="chat-messages">
          {chatMessages.map((msg, index) => (
            <div key={index} className={`message ${msg.sender}`}>
              {msg.text}
            </div>
          ))}
          {loading && (
            <div className="message assistant">
              <Loader2 className="animate-spin" size={20} /> Processing...
            </div>
          )}
        </div>

        <form className="chat-input-area" onSubmit={handleSendMessage}>
          {/* Hidden File Input */}
          <input 
            type="file" 
            accept="application/pdf"
            ref={fileInputRef}
            onChange={handleFileUpload}
            className="file-input"
          />
          
          {/* Upload Button */}
          <button 
            type="button" 
            className="icon-btn"
            onClick={() => fileInputRef.current.click()}
            disabled={loading}
            title="Upload PDF Document"
          >
            <Paperclip size={20} />
          </button>
          
          {/* Text Input */}
          <input 
            type="text" 
            className="chat-input" 
            placeholder="Describe complaint or ask for updates..."
            value={chatInput}
            onChange={(e) => setChatInput(e.target.value)}
            disabled={loading}
          />
          
          {/* Send Button */}
          <button 
            type="submit" 
            className="icon-btn"
            disabled={loading || !chatInput.trim()}
          >
            <Send size={20} />
          </button>
        </form>
      </div>
    </div>
  );
}

export default App;