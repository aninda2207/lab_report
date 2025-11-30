/**
 * API client functions using Axios
 */
import axios, { AxiosError, AxiosInstance } from 'axios';
import type {
  TestSummary,
  TestDetail,
  EvaluationRequest,
  EvaluationResult,
  ApiError,
} from '../types/api';

// Configure API base URL from environment variable
const API_BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000/api';

// Create axios instance with default config
let apiClient: AxiosInstance = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
  timeout: 10000, // 10 second timeout
});

// Export for testing purposes
export const setApiClient = (client: AxiosInstance) => {
  apiClient = client;
};

// Error handler helper
const handleApiError = (error: unknown): never => {
  // Re-throw if it's already an Error (like validation errors)
  if (error instanceof Error && !axios.isAxiosError(error)) {
    throw error;
  }
  
  if (axios.isAxiosError(error)) {
    const axiosError = error as AxiosError<ApiError>;
    
    // Handle specific HTTP status codes with user-friendly messages
    if (axiosError.response) {
      const status = axiosError.response.status;
      const detail = axiosError.response.data?.detail;
      
      switch (status) {
        case 400:
          throw new Error(detail || 'Invalid request. Please check your input and try again.');
        case 404:
          throw new Error(detail || 'The requested resource was not found.');
        case 422:
          throw new Error(detail || 'Validation error. Please check your input.');
        case 500:
          throw new Error('Server error. Please try again later.');
        case 503:
          throw new Error('Service temporarily unavailable. Please try again in a moment.');
        default:
          throw new Error(detail || `Request failed with status ${status}`);
      }
    }
    
    // Handle network errors
    if (axiosError.code === 'ECONNABORTED') {
      throw new Error('Request timeout. Please check your connection and try again.');
    }
    
    if (axiosError.code === 'ERR_NETWORK') {
      throw new Error('Network error. Please check your internet connection.');
    }
    
    if (axiosError.message) {
      throw new Error(axiosError.message);
    }
  }
  
  throw new Error('An unexpected error occurred. Please try again.');
};

/**
 * Get all tests or filter by popular tests
 * @param popular - If true, only return popular tests
 * @returns List of test summaries
 */
export const getTests = async (popular?: boolean): Promise<TestSummary[]> => {
  try {
    const params = popular ? { popular: true } : {};
    const response = await apiClient.get<TestSummary[]>('/tests', { params });
    return response.data;
  } catch (error) {
    return handleApiError(error);
  }
};

/**
 * Search tests by name or abbreviation
 * @param query - Search query string
 * @returns List of matching test summaries
 */
export const searchTests = async (query: string): Promise<TestSummary[]> => {
  try {
    if (!query || query.trim().length === 0) {
      throw new Error('Search query cannot be empty');
    }
    const response = await apiClient.get<TestSummary[]>('/tests/search', {
      params: { q: query },
    });
    return response.data;
  } catch (error) {
    return handleApiError(error);
  }
};

/**
 * Get detailed test information by ID
 * @param testId - Test ID
 * @returns Detailed test information
 */
export const getTestById = async (testId: number): Promise<TestDetail> => {
  try {
    const response = await apiClient.get<TestDetail>(`/tests/${testId}`);
    return response.data;
  } catch (error) {
    return handleApiError(error);
  }
};

/**
 * Evaluate a test value against reference ranges
 * @param request - Evaluation request data
 * @returns Evaluation result with interpretation
 */
export const evaluateTest = async (
  request: EvaluationRequest
): Promise<EvaluationResult> => {
  try {
    const response = await apiClient.post<EvaluationResult>('/evaluate', request);
    return response.data;
  } catch (error) {
    return handleApiError(error);
  }
};
