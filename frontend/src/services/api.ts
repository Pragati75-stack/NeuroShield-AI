import axios, { AxiosError } from "axios";
import type {
    HealthResponse,
    SignupRequest,
    LoginRequest,
    UserResponse,
    PredictionHistoryRequest,
    PredictionHistoryResponse,
    PagedResponse,
} from "./types";

const api = axios.create({
    baseURL: import.meta.env.VITE_API_BASE_URL ?? "http://localhost:8080",
    headers: {
        "Content-Type": "application/json",
    },
});

export default api;

// Health
export const getHealth = () =>
    api.get<HealthResponse>("/api/health").then((r) => r.data);

// Users
export const signup = (body: SignupRequest) =>
    api.post<UserResponse>("/api/users/signup", body).then((r) => r.data);

export const login = (body: LoginRequest) =>
    api.post<UserResponse>("/api/users/login", body).then((r) => r.data);

// Prediction history
export const createPrediction = (body: PredictionHistoryRequest) =>
    api
        .post<PredictionHistoryResponse>("/api/prediction-history", body)
        .then((r) => r.data);

export const listPredictions = (page = 0, size = 20) =>
    api
        .get<PagedResponse<PredictionHistoryResponse>>("/api/prediction-history", {
            params: { page, size },
        })
        .then((r) => r.data);

export const getPrediction = (id: number) =>
    api
        .get<PredictionHistoryResponse>(`/api/prediction-history/${id}`)
        .then((r) => r.data);

// Pulls a readable message out of the backend's ErrorResponse
export function getErrorMessage(err: unknown): string {
    if (axios.isAxiosError(err)) {
        const e = err as AxiosError<{ message?: string }>;
        if (!e.response) return "Cannot reach the server. Is the backend running?";
        return e.response.data?.message ?? `Request failed (${e.response.status})`;
    }
    return "Something went wrong";
}