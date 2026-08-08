import { createSlice, createAsyncThunk } from '@reduxjs/toolkit';
import axios from 'axios';

const API_BASE_URL = 'http://localhost:8000/api';

const initialState = {
  complaint_details: {
    product_name: '',
    product_strength: '',
    batch_number: '',
    mfg_date: '',
    exp_date: '',
    affected_quantity: '',
    complaint_description: '',
  },
  risk_assessment: {
    severity: '',
    next_action: '',
    risk_details: '',
  },
  chatMessages: [
    {
      sender: 'assistant',
      text: 'Hello! I am your AIVOA Copilot. You can describe a complaint, ask to update specific fields, or upload a complaint PDF.',
    },
  ],
  loading: false,
  error: null,
};

// Async thunk: Send user text prompt and current state to backend
export const sendChatMessage = createAsyncThunk(
  'complaint/sendChatMessage',
  async (promptText, { getState, rejectWithValue }) => {
    try {
      const { complaint } = getState();
      const currentState = {
        complaint_details: complaint.complaint_details,
        risk_assessment: complaint.risk_assessment,
      };

      const response = await axios.post(`${API_BASE_URL}/chat`, {
        prompt: promptText,
        current_state: currentState,
      });

      return { promptText, responseData: response.data };
    } catch (err) {
      return rejectWithValue(err.response?.data?.detail || 'Failed to process prompt.');
    }
  }
);

// Async thunk: Upload PDF document to backend
export const uploadComplaintPDF = createAsyncThunk(
  'complaint/uploadPDF',
  async (file, { getState, rejectWithValue }) => {
    try {
      const { complaint } = getState();
      const currentState = {
        complaint_details: complaint.complaint_details,
        risk_assessment: complaint.risk_assessment,
      };

      const formData = new FormData();
      formData.append('file', file);
      formData.append('current_state_json', JSON.stringify(currentState));

      const response = await axios.post(`${API_BASE_URL}/upload`, formData, {
        headers: { 'Content-Type': 'multipart/form-data' },
      });

      return { fileName: file.name, responseData: response.data };
    } catch (err) {
      return rejectWithValue(err.response?.data?.detail || 'Failed to extract PDF data.');
    }
  }
);

const complaintSlice = createSlice({
  name: 'complaint',
  initialState,
  reducers: {
    updateFormField: (state, action) => {
      const { field, value } = action.payload;
      state.complaint_details[field] = value;
    },
    resetForm: () => initialState,
  },
  extraReducers: (builder) => {
    builder
      // Handle sendChatMessage
      .addCase(sendChatMessage.pending, (state, action) => {
        state.loading = true;
        state.error = null;
        state.chatMessages.push({
          sender: 'user',
          text: action.meta.arg,
        });
      })
      .addCase(sendChatMessage.fulfilled, (state, action) => {
        state.loading = false;
        state.complaint_details = action.payload.responseData.complaint_details;
        state.risk_assessment = action.payload.responseData.risk_assessment;
        state.chatMessages.push({
          sender: 'assistant',
          text: 'Form details and risk assessment updated based on your input.',
        });
      })
      .addCase(sendChatMessage.rejected, (state, action) => {
        state.loading = false;
        state.error = action.payload;
        state.chatMessages.push({
          sender: 'assistant',
          text: `Error: ${action.payload}`,
        });
      })
      // Handle uploadComplaintPDF
      .addCase(uploadComplaintPDF.pending, (state, action) => {
        state.loading = true;
        state.error = null;
        state.chatMessages.push({
          sender: 'user',
          text: `Uploaded file: ${action.meta.arg.name}`,
        });
      })
      .addCase(uploadComplaintPDF.fulfilled, (state, action) => {
        state.loading = false;
        state.complaint_details = action.payload.responseData.complaint_details;
        state.risk_assessment = action.payload.responseData.risk_assessment;
        state.chatMessages.push({
          sender: 'assistant',
          text: `Extracted information from ${action.payload.fileName} and populated the form.`,
        });
      })
      .addCase(uploadComplaintPDF.rejected, (state, action) => {
        state.loading = false;
        state.error = action.payload;
        state.chatMessages.push({
          sender: 'assistant',
          text: `PDF Extraction Error: ${action.payload}`,
        });
      });
  },
});

export const { updateFormField, resetForm } = complaintSlice.actions;
export default complaintSlice.reducer;