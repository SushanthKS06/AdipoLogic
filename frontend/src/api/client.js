import axios from 'axios';

const client = axios.create({
    baseURL: import.meta.env.VITE_API_URL || 'http://localhost:8000/api/v1',
    headers: {
        'Content-Type': 'application/json',
    },
});

export const predictRisk = async (data) => {
    const response = await client.post('/predict', data);
    return response.data;
};

export const generatePlan = async (data) => {
    const response = await client.post('/personalize', data);
    return response.data;
};

export default client;
