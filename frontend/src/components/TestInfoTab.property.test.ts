/**
 * Property-based tests for TestInfoTab information completeness
 * 
 * Feature: lab-test-interpreter, Property 15: Test information completeness
 * Validates: Requirements 6.2, 6.3, 6.4, 6.5
 * 
 * This module uses property-based testing with fast-check to verify that
 * test information displays include all required educational content:
 * - Description (what the test measures)
 * - Clinical uses
 * - Factors affecting results
 * - Consultation guidance
 */
import { describe, it, expect, afterEach } from 'vitest';
import * as fc from 'fast-check';
import { render, screen, cleanup } from '@testing-library/react';
import { TestInfoTab } from './TestInfoTab';
import type { TestDetail } from '../types/api';

// Clean up after each test to prevent DOM pollution
afterEach(() => {
  cleanup();
});

/**
 * Generator for valid TestDetail objects with varying completeness
 */
const testDetailArbitrary: fc.Arbitrary<TestDetail> = fc.record({
  id: fc.integer({ min: 1, max: 1000 }),
  name: fc.string({ minLength: 3, maxLength: 50 }),
  short_name: fc.option(fc.string({ minLength: 2, maxLength: 10 }), { nil: null }),
  description: fc.option(fc.string({ minLength: 10, maxLength: 200 }), { nil: null }),
  body_system: fc.option(
    fc.constantFrom(
      'Hematology',
      'Metabolic',
      'Kidney Function',
      'Liver Function',
      'Cardiac',
      'Endocrine'
    ),
    { nil: null }
  ),
  notes_general: fc.option(fc.string({ minLength: 10, maxLength: 200 }), { nil: null }),
  valid_units: fc.array(
    fc.record({
      id: fc.integer({ min: 1, max: 100 }),
      name: fc.string({ minLength: 3, maxLength: 20 }),
      symbol: fc.string({ minLength: 1, maxLength: 10 }),
      is_base_unit: fc.boolean(),
    }),
    { minLength: 1, maxLength: 5 }
  ),
  common_populations: fc.array(
    fc.constantFrom('adult_general', 'adult_male', 'adult_female', 'pediatric'),
    { minLength: 1, maxLength: 4 }
  ),
});

describe('TestInfoTab Property-Based Tests', () => {
  describe('Property 15: Test information completeness', () => {
    /**
     * Property: For any test, the test information display should include
     * description (what it measures), clinical uses, factors affecting results,
     * and consultation guidance.
     * 
     * This verifies that all required sections are present in the rendered output,
     * ensuring users receive comprehensive educational information.
     */
    it('should display all required information sections for any test', () => {
      fc.assert(
        fc.property(testDetailArbitrary, (test) => {
          // Render the TestInfoTab component
          const { container } = render(TestInfoTab({ test }));

          // Requirement 6.2: Test description (what it measures)
          const descriptionHeadings = screen.getAllByText('What This Test Measures');
          expect(descriptionHeadings.length).toBeGreaterThan(0);
          expect(descriptionHeadings[0]).toBeInTheDocument();
          
          // Should display either the test's description or a fallback message
          const descriptionText = test.description || 'No description available for this test.';
          expect(container.textContent).toContain(descriptionText);

          // Requirement 6.3: Clinical uses
          const clinicalUsesHeadings = screen.getAllByText('Clinical Uses');
          expect(clinicalUsesHeadings.length).toBeGreaterThan(0);
          expect(clinicalUsesHeadings[0]).toBeInTheDocument();
          
          // Should mention the body system or provide generic text
          if (test.body_system) {
            expect(container.textContent).toContain(test.body_system);
          } else {
            expect(container.textContent).toContain('various body systems');
          }
          
          // Should include standard clinical use bullets
          expect(container.textContent).toContain('Screen for and diagnose medical conditions');
          expect(container.textContent).toContain('Monitor treatment effectiveness');
          expect(container.textContent).toContain('Assess overall health status');

          // Requirement 6.4: Factors affecting results
          const factorsHeadings = screen.getAllByText('Factors That Can Affect Results');
          expect(factorsHeadings.length).toBeGreaterThan(0);
          expect(factorsHeadings[0]).toBeInTheDocument();
          
          // Should display either the test's notes or generic factors
          const factorsText = test.notes_general || 
            'Various factors can affect test results including diet, medications, time of day, and individual health conditions.';
          expect(container.textContent).toContain(factorsText);
          
          // Should include standard factor bullets
          expect(container.textContent).toContain('Recent food or beverage intake');
          expect(container.textContent).toContain('Physical activity levels');
          expect(container.textContent).toContain('Medications and supplements');

          // Requirement 6.5: When to consult a healthcare provider
          const consultationHeadings = screen.getAllByText('When to Consult a Healthcare Provider');
          expect(consultationHeadings.length).toBeGreaterThan(0);
          expect(consultationHeadings[0]).toBeInTheDocument();
          
          // Should include consultation guidance
          expect(container.textContent).toContain('You should consult with a qualified healthcare provider if:');
          expect(container.textContent).toContain('Your test results are outside the reference range');
          expect(container.textContent).toContain('You have symptoms that concern you');
          expect(container.textContent).toContain('You have questions about what your results mean');

          // Requirement 6.5: Educational disclaimers
          const disclaimerHeadings = screen.getAllByText('EDUCATIONAL INFORMATION ONLY');
          expect(disclaimerHeadings.length).toBeGreaterThan(0);
          expect(disclaimerHeadings[0]).toBeInTheDocument();
          
          expect(container.textContent).toContain('This information is provided for educational purposes only');
          expect(container.textContent).toContain('not a substitute for professional medical advice');
          expect(container.textContent).toContain('Always seek the advice of your physician');

          return true;
        }),
        { numRuns: 100 } // Run 100 iterations as specified in design doc
      );
    });

    /**
     * Property: For any test with a description, that description should be displayed.
     * 
     * This ensures that when test-specific information is available, it is shown
     * to the user rather than generic fallback text.
     */
    it('should display test-specific description when available', () => {
      fc.assert(
        fc.property(
          testDetailArbitrary.filter(test => test.description !== null),
          (test) => {
            const { container } = render(TestInfoTab({ test }));
            
            // The specific description should be present
            expect(container.textContent).toContain(test.description!);
            
            // The fallback message should NOT be present
            expect(container.textContent).not.toContain('No description available for this test.');
            
            return true;
          }
        ),
        { numRuns: 100 }
      );
    });

    /**
     * Property: For any test with notes_general, those notes should be displayed.
     * 
     * This ensures that test-specific factors affecting results are shown when available.
     */
    it('should display test-specific factors when available', () => {
      fc.assert(
        fc.property(
          testDetailArbitrary.filter(test => test.notes_general !== null),
          (test) => {
            const { container } = render(TestInfoTab({ test }));
            
            // The specific notes should be present
            expect(container.textContent).toContain(test.notes_general!);
            
            return true;
          }
        ),
        { numRuns: 100 }
      );
    });

    /**
     * Property: For any test with a body_system, that system should be mentioned
     * in the clinical uses section.
     * 
     * This ensures that body system information is incorporated into the educational content.
     */
    it('should incorporate body system into clinical uses when available', () => {
      fc.assert(
        fc.property(
          testDetailArbitrary.filter(test => test.body_system !== null),
          (test) => {
            const { container } = render(TestInfoTab({ test }));
            
            // The body system should be mentioned in clinical uses
            expect(container.textContent).toContain(test.body_system!);
            
            return true;
          }
        ),
        { numRuns: 100 }
      );
    });

    /**
     * Property: For any test without optional fields, fallback content should be displayed.
     * 
     * This ensures that even when test-specific information is missing, users still
     * receive useful educational content.
     */
    it('should display fallback content when optional fields are missing', () => {
      fc.assert(
        fc.property(
          testDetailArbitrary.map(test => ({
            ...test,
            description: null,
            body_system: null,
            notes_general: null,
          })),
          (test) => {
            const { container } = render(TestInfoTab({ test }));
            
            // Should show fallback description
            expect(container.textContent).toContain('No description available for this test.');
            
            // Should show generic body system text
            expect(container.textContent).toContain('various body systems');
            
            // Should show generic factors text
            expect(container.textContent).toContain('Various factors can affect test results');
            
            // All required sections should still be present
            expect(screen.getAllByText('What This Test Measures')[0]).toBeInTheDocument();
            expect(screen.getAllByText('Clinical Uses')[0]).toBeInTheDocument();
            expect(screen.getAllByText('Factors That Can Affect Results')[0]).toBeInTheDocument();
            expect(screen.getAllByText('When to Consult a Healthcare Provider')[0]).toBeInTheDocument();
            
            return true;
          }
        ),
        { numRuns: 100 }
      );
    });

    /**
     * Property: The disclaimer should always be present regardless of test data.
     * 
     * This is a critical safety requirement - the educational disclaimer must
     * always be shown to users.
     */
    it('should always display educational disclaimer for any test', () => {
      fc.assert(
        fc.property(testDetailArbitrary, (test) => {
          const { container } = render(TestInfoTab({ test }));
          
          // Disclaimer heading must be present
          const disclaimerHeadings = screen.getAllByText('EDUCATIONAL INFORMATION ONLY');
          expect(disclaimerHeadings.length).toBeGreaterThan(0);
          expect(disclaimerHeadings[0]).toBeInTheDocument();
          
          // Key disclaimer phrases must be present
          expect(container.textContent).toContain('educational purposes only');
          expect(container.textContent).toContain('not a substitute for professional medical advice');
          expect(container.textContent).toContain('Always seek the advice of your physician');
          expect(container.textContent).toContain('Never disregard professional medical advice');
          
          return true;
        }),
        { numRuns: 100 }
      );
    });

    /**
     * Property: All four main sections should be present in the correct order.
     * 
     * This ensures a consistent user experience with information presented
     * in a logical sequence.
     */
    it('should display sections in the correct order', () => {
      fc.assert(
        fc.property(testDetailArbitrary, (test) => {
          const { container } = render(TestInfoTab({ test }));
          
          const fullText = container.textContent || '';
          
          // Find positions of each section heading
          const descriptionPos = fullText.indexOf('What This Test Measures');
          const clinicalUsesPos = fullText.indexOf('Clinical Uses');
          const factorsPos = fullText.indexOf('Factors That Can Affect Results');
          const consultationPos = fullText.indexOf('When to Consult a Healthcare Provider');
          const disclaimerPos = fullText.indexOf('EDUCATIONAL INFORMATION ONLY');
          
          // All sections should be present
          expect(descriptionPos).toBeGreaterThan(-1);
          expect(clinicalUsesPos).toBeGreaterThan(-1);
          expect(factorsPos).toBeGreaterThan(-1);
          expect(consultationPos).toBeGreaterThan(-1);
          expect(disclaimerPos).toBeGreaterThan(-1);
          
          // Sections should appear in order
          expect(descriptionPos).toBeLessThan(clinicalUsesPos);
          expect(clinicalUsesPos).toBeLessThan(factorsPos);
          expect(factorsPos).toBeLessThan(consultationPos);
          expect(consultationPos).toBeLessThan(disclaimerPos);
          
          return true;
        }),
        { numRuns: 100 }
      );
    });
  });

  describe('Accessibility and Safety', () => {
    /**
     * Property: All section headings should be properly marked up for accessibility.
     * 
     * This ensures screen reader users can navigate the information effectively.
     */
    it('should have proper heading structure for any test', () => {
      fc.assert(
        fc.property(testDetailArbitrary, (test) => {
          render(TestInfoTab({ test }));
          
          // All main sections should be h3 headings (component="h3")
          const headings = [
            'What This Test Measures',
            'Clinical Uses',
            'Factors That Can Affect Results',
            'When to Consult a Healthcare Provider',
          ];
          
          headings.forEach(heading => {
            const elements = screen.getAllByText(heading);
            expect(elements.length).toBeGreaterThan(0);
            expect(elements[0]).toBeInTheDocument();
            // The heading should be in the document and visible
            expect(elements[0]).toBeVisible();
          });
          
          return true;
        }),
        { numRuns: 100 }
      );
    });

    /**
     * Property: The disclaimer should have appropriate ARIA attributes.
     * 
     * This ensures the critical disclaimer is properly announced to screen readers.
     */
    it('should have accessible disclaimer for any test', () => {
      fc.assert(
        fc.property(testDetailArbitrary, (test) => {
          render(TestInfoTab({ test }));
          
          // The disclaimer alert should have role="alert" and aria-label
          const disclaimerAlerts = screen.getAllByRole('alert');
          const disclaimerAlert = disclaimerAlerts.find(alert => 
            alert.getAttribute('aria-label') === 'Educational disclaimer'
          );
          expect(disclaimerAlert).toBeDefined();
          expect(disclaimerAlert).toBeInTheDocument();
          
          return true;
        }),
        { numRuns: 100 }
      );
    });
  });
});
