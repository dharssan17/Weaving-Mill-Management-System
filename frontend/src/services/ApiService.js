import axios from 'axios';

// The base URL can be configured via environment variables
const API_BASE_URL = process.env.REACT_APP_BOT_API_URL || 'http://localhost:5001/api/bot';

const apiClient = axios.create({
  baseURL: API_BASE_URL,
  timeout: 30000, // 30 seconds timeout to accommodate PyMongo cold start
  headers: {
    'Content-Type': 'application/json'
  }
});

// Optionally attach token if needed by the Flask backend
apiClient.interceptors.request.use((config) => {
  const token = localStorage.getItem('token');
  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

/**
 * Handles axios errors and throws user-friendly chatbot messages.
 */
const handleApiError = (error) => {
  if (error.response) {
    // The request was made and the server responded with a status code
    // that falls out of the range of 2xx
    if (error.response.status === 404) {
      throw new Error("I couldn't find the requested information in the system. Please verify the details and try again.");
    } else if (error.response.status >= 500) {
      throw new Error("The backend server is currently experiencing issues. Please try again later.");
    } else {
      throw new Error(`The server returned an error (${error.response.status}). Please try again.`);
    }
  } else if (error.request) {
    // The request was made but no response was received
    if (error.code === 'ECONNABORTED' || (error.message && error.message.toLowerCase().includes('timeout'))) {
      throw new Error("The request to the server timed out. Please check your connection and try again.");
    }
    throw new Error("I'm unable to reach the backend server right now. Please check your network connection.");
  } else {
    // Something happened in setting up the request
    throw new Error("An unexpected error occurred while communicating with the server.");
  }
};

export const ApiService = {
  sendChatMessage: async (message, conversationId) => {
    try {
      console.log('Sending message →', { message, conversationId });
      const response = await apiClient.post('/chat', {
        message,
        conversationId,
      });
      console.log('Received response ←', response.data);
      return response.data.data;
    } catch (error) {
      console.error('Error in sendChatMessage:', error);
      throw new Error("I'm unable to reach the AI assistant. Please try again.");
    }
  },

  getAllOrders: async () => {
    try {
      const response = await apiClient.get('/orders');
      return response.data.data;
    } catch (error) {
      handleApiError(error);
    }
  },

  getOrder: async (designNo) => {
    try {
      const response = await apiClient.get(`/orders/${designNo}`);
      return response.data.data;
    } catch (error) {
      handleApiError(error);
    }
  },

  getOrdersByCustomer: async (customerName) => {
    try {
      const response = await apiClient.get('/orders', { params: { customer: customerName } });
      return response.data.data;
    } catch (error) {
      handleApiError(error);
    }
  },

  getProductionSummary: async () => {
    try {
      const response = await apiClient.get('/production/summary');
      return response.data.data;
    } catch (error) {
      handleApiError(error);
    }
  },

  getProductionForDesign: async (designNo) => {
    try {
      const response = await apiClient.get(`/production/${encodeURIComponent(designNo)}`);
      return response.data.data;
    } catch (error) {
      handleApiError(error);
    }
  },

  getPendingOrders: async () => {
    try {
      const response = await apiClient.get('/orders/pending');
      return response.data.data;
    } catch (error) {
      handleApiError(error);
    }
  },

  getCompletedOrders: async () => {
    try {
      const response = await apiClient.get('/orders/completed');
      return response.data.data;
    } catch (error) {
      handleApiError(error);
    }
  },

  getPendingQC: async () => {
    try {
      const response = await apiClient.get('/quality/pending');
      return response.data.data;
    } catch (error) {
      handleApiError(error);
    }
  },

  getPackingStatus: async () => {
    try {
      const response = await apiClient.get('/packing/status');
      return response.data.data;
    } catch (error) {
      handleApiError(error);
    }
  },

  getDispatchStatus: async () => {
    try {
      const response = await apiClient.get('/dispatch/status');
      return response.data.data;
    } catch (error) {
      handleApiError(error);
    }
  },

  searchInvoice: async (invoiceNumber) => {
    try {
      const response = await apiClient.get(`/invoices/${invoiceNumber}`);
      return response.data.data;
    } catch (error) {
      handleApiError(error);
    }
  },

  searchDeliveryChallan: async (challanNumber) => {
    try {
      const response = await apiClient.get(`/challans/${challanNumber}`);
      return response.data.data;
    } catch (error) {
      handleApiError(error);
    }
  },

  searchYarnReturn: async (referenceNumber) => {
    try {
      const response = await apiClient.get(`/yarn-returns/${referenceNumber}`);
      return response.data.data;
    } catch (error) {
      handleApiError(error);
    }
  },

  searchPurchaseOrder: async (poNumber) => {
    try {
      const response = await apiClient.get(`/purchase-orders/${poNumber}`);
      return response.data.data;
    } catch (error) {
      handleApiError(error);
    }
  },

  getRunningLooms: async () => {
    try {
      const response = await apiClient.get('/looms/running');
      return response.data.data;
    } catch (error) {
      handleApiError(error);
    }
  },

  getIdleLooms: async () => {
    try {
      const response = await apiClient.get('/looms/idle');
      return response.data.data;
    } catch (error) {
      handleApiError(error);
    }
  },

  getWorkflow: async (designNo) => {
    try {
      const endpoint = designNo ? `/workflow/${designNo}` : '/workflow';
      const response = await apiClient.get(endpoint);
      return response.data.data;
    } catch (error) {
      handleApiError(error);
    }
  }
};
