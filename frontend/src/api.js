import axios from 'axios';
const API = 'https://cityride-insights.onrender.com/api';

export const getHourly = () => axios.get(`${API}/hourly`).then(r => r.data);
export const getZones = () => axios.get(`${API}/zones`).then(r => r.data);
export const getFareDistance = () => axios.get(`${API}/fare_distance`).then(r => r.data);
export const getPayment = () => axios.get(`${API}/payment`).then(r => r.data);
export const getSurge = () => axios.get(`${API}/surge`).then(r => r.data);
