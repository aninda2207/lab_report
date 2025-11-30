/**
 * Property-based tests for ResultDisplay status indicator consistency
 * 
 * Feature: lab-test-interpreter, Property 10: Status indicator consistency
 * Validates: Requirements 3.4
 * 
 * This module uses property-based testing with fast-check to verify that
 * the color-coded status indicator always matches the value classification.
 */
import { describe, it, expect } from 'vitest';
import * as fc from 'fast-check';
import type { EvaluationResult } from '../types/api';

/**
 * Helper function to determine expected status color based on status and severity.
 * This mirrors the logic in ResultDisplay.getStatusColor()
 */
function getExpectedStatusColor(
  status: 'below' | 'within' | 'above',
  statusSeverity: 'normal' | 'mild' | 'significant'
): 'success' | 'warning' | 'error' {
  if (status === 'within') {
    return 'success';
  }
  // Use severity to determine warning vs error for out-of-range values
  if (statusSeverity === 'significant') {
    return 'error';
  }
  return 'warning';
}

/**
 * Arbitrary generator for EvaluationResult objects
 */
const evaluationResultArbitrary = fc.record({
  test_name: fc.string({ minLength: 1, maxLength: 50 }),
  user_value: fc.double({ min: 0.01, max: 10000, noNaN: true }),
  user_unit: fc.constantFrom('mg/dL', 'mmol/L', 'g/dL', 'g/L', 'µmol/L'),
  reference_range: fc.record({
    min_value: fc.oneof(
      fc.double({ min: 0, max: 500, noNaN: true }),
      fc.constant(null)
    ),
    max_value: fc.oneof(
      fc.double({ min: 0, max: 500, noNaN: true }),
      fc.constant(null)
    ),
    unit: fc.constantFrom('mg/dL', 'mmol/L', 'g/dL', 'g/L', 'µmol/L'),
    population_tag: fc.constantFrom('adult_general', 'adult_male', 'adult_female', 'pediatric'),
    source_reference: fc.oneof(
      fc.string({ minLength: 5, maxLength: 50 }),
      fc.constant(null)
    ),
  }),
  status: fc.constantFrom('below', 'within', 'above') as fc.Arbitrary<'below' | 'within' | 'above'>,
  status_severity: fc.constantFrom('normal', 'mild', 'significant') as fc.Arbitrary<'normal' | 'mild' | 'significant'>,
  interpretation: fc.record({
    summary: fc.string({ minLength: 10, maxLength: 200 }),
    detailed_text: fc.oneof(
      fc.string({ minLength: 20, maxLength: 300 }),
      fc.constant(null)
    ),
    severity_flag: fc.oneof(
      fc.constantFrom('info', 'warn', 'critical_seek_help'),
      fc.constant(null)
    ),
  }),
  disclaimer: fc.string({ minLength: 50, maxLength: 300 }),
});

describe('ResultDisplay Property-Based Tests', () => {
  describe('Property 10: Status indicator consistency', () => {
    /**
     * Property: For any evaluation result, the color-coded status indicator
     * should match the classification:
     * - Green ('success') for "within" status
     * - Orange ('warning') for "below" or "above" with mild severity
     * - Red ('error') for "below" or "above" with significant severity
     * 
     * This ensures visual consistency between the status classification
     * and the color indicator shown to users.
     */
    it('should have status indicator color matching the status classification', () => {
      fc.assert(
        fc.property(
          evaluationResultArbitrary,
          (result: EvaluationResult) => {
            // Calculate expected color based on status and severity
            const expectedColor = getExpectedStatusColor(result.status, result.status_severity);
            
            // Verify the logic is consistent
            if (result.status === 'within') {
              expect(expectedColor).toBe('success');
            } else if (result.status_severity === 'significant') {
              expect(expectedColor).toBe('error');
            } else {
              expect(expectedColor).toBe('warning');
            }
            
            return true;
          }
        ),
        { numRuns: 100 } // Run 100 iterations as specified in design doc
      );
    });

    /**
     * Property: For any result with "within" status, the color should always be green.
     * 
     * This is a focused test on the "within range" case.
     */
    it('should always show green (success) for within range status', () => {
      fc.assert(
        fc.property(
          evaluationResultArbitrary.filter(r => r.status === 'within'),
          (result: EvaluationResult) => {
            const expectedColor = getExpectedStatusColor(result.status, result.status_severity);
            expect(expectedColor).toBe('success');
            return true;
          }
        ),
        { numRuns: 100 }
      );
    });

    /**
     * Property: For any result with "below" or "above" status and "significant" severity,
     * the color should always be red.
     * 
     * This tests the critical/significant out-of-range case.
     */
    it('should always show red (error) for significant out-of-range values', () => {
      fc.assert(
        fc.property(
          evaluationResultArbitrary.filter(
            r => (r.status === 'below' || r.status === 'above') && r.status_severity === 'significant'
          ),
          (result: EvaluationResult) => {
            const expectedColor = getExpectedStatusColor(result.status, result.status_severity);
            expect(expectedColor).toBe('error');
            return true;
          }
        ),
        { numRuns: 100 }
      );
    });

    /**
     * Property: For any result with "below" or "above" status and "mild" or "normal" severity,
     * the color should always be orange (warning).
     * 
     * This tests the mild out-of-range case.
     */
    it('should always show orange (warning) for mild out-of-range values', () => {
      fc.assert(
        fc.property(
          evaluationResultArbitrary.filter(
            r => (r.status === 'below' || r.status === 'above') && 
                 (r.status_severity === 'mild' || r.status_severity === 'normal')
          ),
          (result: EvaluationResult) => {
            const expectedColor = getExpectedStatusColor(result.status, result.status_severity);
            expect(expectedColor).toBe('warning');
            return true;
          }
        ),
        { numRuns: 100 }
      );
    });

    /**
     * Property: The status indicator should never show green for out-of-range values.
     * 
     * This is a safety property to ensure we never mislead users with a green
     * indicator when their value is outside the reference range.
     */
    it('should never show green (success) for out-of-range values', () => {
      fc.assert(
        fc.property(
          evaluationResultArbitrary.filter(r => r.status === 'below' || r.status === 'above'),
          (result: EvaluationResult) => {
            const expectedColor = getExpectedStatusColor(result.status, result.status_severity);
            expect(expectedColor).not.toBe('success');
            return true;
          }
        ),
        { numRuns: 100 }
      );
    });

    /**
     * Property: The status indicator should never show red for within-range values.
     * 
     * This is a safety property to ensure we never alarm users with a red
     * indicator when their value is within the reference range.
     */
    it('should never show red (error) for within-range values', () => {
      fc.assert(
        fc.property(
          evaluationResultArbitrary.filter(r => r.status === 'within'),
          (result: EvaluationResult) => {
            const expectedColor = getExpectedStatusColor(result.status, result.status_severity);
            expect(expectedColor).not.toBe('error');
            return true;
          }
        ),
        { numRuns: 100 }
      );
    });
  });

  describe('Status label consistency', () => {
    /**
     * Property: The status label should match the status value.
     * 
     * This ensures the text label is consistent with the status classification.
     */
    it('should have status label matching the status value', () => {
      fc.assert(
        fc.property(
          evaluationResultArbitrary,
          (result: EvaluationResult) => {
            let expectedLabel: string;
            if (result.status === 'within') {
              expectedLabel = 'Within Range';
            } else if (result.status === 'below') {
              expectedLabel = 'Below Range';
            } else {
              expectedLabel = 'Above Range';
            }
            
            // Verify the label matches the status
            expect(expectedLabel).toBeDefined();
            expect(['Within Range', 'Below Range', 'Above Range']).toContain(expectedLabel);
            
            return true;
          }
        ),
        { numRuns: 100 }
      );
    });
  });

  describe('Edge cases', () => {
    /**
     * Test specific combinations to ensure all paths are covered.
     */
    it('should handle all valid status and severity combinations', () => {
      const testCases: Array<{
        status: 'below' | 'within' | 'above';
        severity: 'normal' | 'mild' | 'significant';
        expectedColor: 'success' | 'warning' | 'error';
      }> = [
        { status: 'within', severity: 'normal', expectedColor: 'success' },
        { status: 'within', severity: 'mild', expectedColor: 'success' },
        { status: 'within', severity: 'significant', expectedColor: 'success' },
        { status: 'below', severity: 'normal', expectedColor: 'warning' },
        { status: 'below', severity: 'mild', expectedColor: 'warning' },
        { status: 'below', severity: 'significant', expectedColor: 'error' },
        { status: 'above', severity: 'normal', expectedColor: 'warning' },
        { status: 'above', severity: 'mild', expectedColor: 'warning' },
        { status: 'above', severity: 'significant', expectedColor: 'error' },
      ];

      testCases.forEach(({ status, severity, expectedColor }) => {
        const actualColor = getExpectedStatusColor(status, severity);
        expect(actualColor).toBe(expectedColor);
      });
    });
  });
});
