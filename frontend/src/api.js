import axios from 'axios';

const API_BASE_URL = 'http://localhost:8000'; // Make sure this matches your backend URL

export const api = {
    uploadFile: async (file, contextType) => {
        const formData = new FormData();
        formData.append('file', file);

        try {
            const response = await axios.post(`${API_BASE_URL}/upload`, formData, {
                params: { context_type: contextType },
                headers: {
                    'Content-Type': 'multipart/form-data',
                },
            });
            return response.data;
        } catch (error) {
            console.error('Error uploading file:', error);
            throw error;
        }
    },

    query: async (prompt, history = []) => {
        try {
            const response = await axios.post(`${API_BASE_URL}/query`, {
                prompt,
                chat_history: history
            });
            return response.data;
        } catch (error) {
            console.error('Error querying:', error);
            throw error;
        }
    },
};
