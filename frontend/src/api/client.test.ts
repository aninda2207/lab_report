/**
 * Tests for API client functions
 */
import { describe, it, expect, vi, beforeEach } from 'vitest';
import { setApiClient, getTests, searchTests, getTestById, evaluateTest } from './client';
import type { TestSummary, TestDetail, EvaluationResult } from '../types/api';

describe('API Client', () => {
  let mockGet: ReturnType<typeof vi.fn>;
  let mockPost: ReturnType<typeof vi.fn>;

  beforeEach(() => {
    mockGet = vi.fn();
    mockPost = vi.fn();
    
    // Set up mock axios instance
    setApiClient({
      get: mockGet,
      post: mockPost,
    } as any);
  });

  describe('getTests', () => {
    it('should fetch all tests', async () => {
      const mockTests: TestSummary[] = [
        {
          id: 1,
          name: 'Glucose',
          short_name: 'GLU',
          body_system: 'Metabolic',
          is_popular: true,
        },
      ];

      mockGet.mockResolvedValue({ data: mockTests });

      const result = await getTests();
      expect(result).toEqual(mockTests);
      expect(mockGet).toHaveBeenCalledWith('/tests', { params: {} });
    });

    it('should fetch popular tests when popular=true', async () => {
      const mockTests: TestSummary[] = [
        {
          id: 1,
          name: 'Glucose',
          short_name: 'GLU',
          body_system: 'Metabolic',
          is_popular: true,
        },
      ];

      mockGet.mockResolvedValue({ data: mockTests });

      await getTests(true);
      expect(mockGet).toHaveBeenCalledWith('/tests', { params: { popular: true } });
    });
  });

  describe('searchTests', () => {
    it('should search tests by query', async () => {
      const mockTests: TestSummary[] = [
        {
          id: 1,
          name: 'Glucose',
          short_name: 'GLU',
          body_system: 'Metabolic',
          is_popular: true,
        },
      ];

      mockGet.mockResolvedValue({ data: mockTests });

      const result = await searchTests('glucose');
      expect(result).toEqual(mockTests);
      expect(mockGet).toHaveBeenCalledWith('/tests/search', { params: { q: 'glucose' } });
    });

    it('should throw error for empty query', async () => {
      await expect(searchTests('')).rejects.toThrow('Search query cannot be empty');
    });

    it('should throw error for whitespace-only query', async () => {
      await expect(searchTests('   ')).rejects.toThrow('Search query cannot be empty');
    });
  });

  describe('getTestById', () => {
    it('should fetch test details by ID', async () => {
      const mockTest: TestDetail = {
        id: 1,
        name: 'Glucose',
        short_name: 'GLU',
        description: 'Blood glucose test',
        body_system: 'Metabolic',
        notes_general: null,
        valid_units: [],
        common_populations: ['adult_general'],
      };

      mockGet.mockResolvedValue({ data: mockTest });

      const result = await getTestById(1);
      expect(result).toEqual(mockTest);
      expect(mockGet).toHaveBeenCalledWith('/tests/1');
    });
  });

  describe('evaluateTest', () => {
    it('should evaluate test value', async () => {
      const mockRequest = {
        test_id: 1,
        value: 95,
        unit_id: 1,
        population: 'adult_general',
      };

      const mockResult: EvaluationResult = {
        test_name: 'Glucose',
        user_value: 95,
        user_unit: 'mg/dL',
        reference_range: {
          min_value: 70,
          max_value: 100,
          unit: 'mg/dL',
          population_tag: 'adult_general',
          source_reference: null,
        },
        status: 'within',
        status_severity: 'normal',
        interpretation: {
          summary: 'Normal glucose level',
          detailed_text: null,
          severity_flag: null,
        },
        disclaimer: 'This is educational only',
      };

      mockPost.mockResolvedValue({ data: mockResult });

      const result = await evaluateTest(mockRequest);
      expect(result).toEqual(mockResult);
      expect(mockPost).toHaveBeenCalledWith('/evaluate', mockRequest);
    });
  });

  describe('error handling', () => {
    it('should handle axios errors with detail message', async () => {
      const axiosError = {
        isAxiosError: true,
        response: {
          data: {
            detail: 'Test not found',
          },
        },
      };

      mockGet.mockRejectedValue(axiosError);

      await expect(getTests()).rejects.toThrow('Test not found');
    });

    it('should handle axios errors with generic message', async () => {
      const axiosError = {
        isAxiosError: true,
        message: 'Network error',
      };

      mockGet.mockRejectedValue(axiosError);

      await expect(getTests()).rejects.toThrow('Network error');
    });

    it('should handle unknown errors', async () => {
      mockGet.mockRejectedValue(new Error('Unknown error'));

      await expect(getTests()).rejects.toThrow('Unknown error');
    });
  });
});
