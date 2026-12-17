// Mirrors the Java DTOs. Long -> number, Instant -> ISO string.

export interface HealthResponse {
    application: string;
    status: string;
    message: string;
}

export interface SignupRequest {
    fullName: string; // max 100
    email: string;    // valid email, max 150
    password: string; // min 8, max 100
}

export interface LoginRequest {
    email: string;
    password: string;
}

export interface UserResponse {
    id: number;
    fullName: string;
    email: string;
    accountStatus: string;
}

export interface PredictionHistoryRequest {
    modelName: string;          // max 100
    riskScore: number;          // 0.0 - 1.0
    decisionThreshold: number;  // 0.0 - 1.0
    predictedClass: string;     // max 50
    inputData: Record<string, unknown>; // must not be empty
    explanation?: Record<string, unknown>;
}

export interface PredictionHistoryResponse {
    id: number;
    modelName: string;
    riskScore: number;
    decisionThreshold: number;
    predictedClass: string;
    inputData: Record<string, unknown>;
    explanation: Record<string, unknown> | null;
    createdAt: string; // ISO-8601, e.g. "2026-12-17T10:15:30Z"
}

export interface PagedResponse<T> {
    content: T[];
    page: number;
    size: number;
    totalElements: number;
    totalPages: number;
}