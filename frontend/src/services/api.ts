import axios from "axios";

const API_BASE_URL = process.env.REACT_APP_API_URL || "http://localhost:5000";

const api = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    "Content-Type": "application/json",
  },
});

// Add a request interceptor to include the auth token
api.interceptors.request.use(
  (config) => {
    const token = localStorage.getItem("access_token");
    if (token) {
      config.headers.Authorization = `Bearer ${token}`;
    }
    return config;
  },
  (error) => {
    return Promise.reject(error);
  }
);

// Auth endpoints
export const login = (username: string, password: string) => {
  return api.post("/auth/login", { username, password });
};

export const refreshToken = () => {
  return api.post("/auth/refresh");
};

// File endpoints
export const getPresignedUrl = (filename: string) => {
  return api.post("/files/presign", { filename });
};

export const registerFile = (fileData: any) => {
  return api.post("/files", fileData);
};

export const getFile = (fileId: string) => {
  return api.get(`/files/${fileId}`);
};

export const getFileClauses = (fileId: string) => {
  return api.get(`/files/${fileId}/clauses`);
};

export default api;
