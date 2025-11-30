/**
 * React Query hooks for API calls
 */
import { useQuery, useMutation, UseQueryResult, UseMutationResult } from '@tanstack/react-query';
import type {
  TestSummary,
  TestDetail,
  EvaluationRequest,
  EvaluationResult,
} from '../types/api';
import { getTests, searchTests, getTestById, evaluateTest } from './client';

/**
 * Hook to fetch all tests or popular tests
 * @param popular - If true, only fetch popular tests
 */
export const useTests = (popular?: boolean): UseQueryResult<TestSummary[], Error> => {
  return useQuery({
    queryKey: ['tests', { popular }],
    queryFn: () => getTests(popular),
    staleTime: 5 * 60 * 1000, // 5 minutes
  });
};

/**
 * Hook to search tests by query
 * @param query - Search query string
 * @param enabled - Whether the query should be enabled
 */
export const useSearchTests = (
  query: string,
  enabled: boolean = true
): UseQueryResult<TestSummary[], Error> => {
  return useQuery({
    queryKey: ['tests', 'search', query],
    queryFn: () => searchTests(query),
    enabled: enabled && query.trim().length > 0,
    staleTime: 2 * 60 * 1000, // 2 minutes
  });
};

/**
 * Hook to fetch test details by ID
 * @param testId - Test ID
 * @param enabled - Whether the query should be enabled
 */
export const useTestById = (
  testId: number | null,
  enabled: boolean = true
): UseQueryResult<TestDetail, Error> => {
  return useQuery({
    queryKey: ['tests', testId],
    queryFn: () => getTestById(testId!),
    enabled: enabled && testId !== null && testId > 0,
    staleTime: 5 * 60 * 1000, // 5 minutes
  });
};

/**
 * Hook to evaluate a test value
 * Returns a mutation that can be triggered with evaluation request data
 */
export const useEvaluateTest = (): UseMutationResult<
  EvaluationResult,
  Error,
  EvaluationRequest,
  unknown
> => {
  return useMutation({
    mutationFn: evaluateTest,
  });
};
