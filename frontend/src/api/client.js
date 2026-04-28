import axios from 'axios';
export const API = import.meta.env.VITE_API_URL || 'http://localhost:8000/api';
export const WS = (import.meta.env.VITE_WS_URL || 'ws://localhost:8000/ws');
export const api = axios.create({ baseURL: API });
api.interceptors.request.use((config)=>{ const t=localStorage.getItem('token'); if(t) config.headers.Authorization=`Bearer ${t}`; return config; });
