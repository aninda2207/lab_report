/**
 * Unit tests for TestInfoTab component
 * Requirements: 6.1, 6.2, 6.3, 6.4, 6.5
 */
import { describe, it, expect } from 'vitest';
import { render, screen } from '@testing-library/react';
import { TestInfoTab } from './TestInfoTab';
import type { TestDetail } from '../types/api';

describe('TestInfoTab', () => {
  // Mock test detail with all fields populated
  const mockTestComplete: TestDetail = {
    id: 1,
    name: 'Glucose',
    short_name: 'GLU',
    description: 'Measures the amount of glucose (sugar) in your blood. Glucose is the main source of energy for your body cells.',
    body_system: 'Metabolic',
    notes_general: 'Fasting is typically required for 8-12 hours before this test. Stress, illness, and certain medications can affect results.',
    valid_units: [
      { id: 1, name: 'milligrams per deciliter', symbol: 'mg/dL', is_base_unit: true },
      { id: 2, name: 'millimoles per liter', symbol: 'mmol/L', is_base_unit: false },
    ],
    common_populations: ['adult_general', 'adult_male', 'adult_female'],
  };

  // Mock test detail with minimal fields (only required fields)
  const mockTestMinimal: TestDetail = {
    id: 2,
    name: 'Hemoglobin',
    short_name: null,
    description: null,
    body_system: null,
    notes_general: null,
    valid_units: [
      { id: 3, name: 'grams per deciliter', symbol: 'g/dL', is_base_unit: true },
    ],
    common_populations: ['adult_general'],
  };

  // Mock test with different body system
  const mockTestKidney: TestDetail = {
    id: 3,
    name: 'Creatinine',
    short_name: 'Cr',
    description: 'Measures creatinine levels in blood to assess kidney function.',
    body_system: 'Kidney Function',
    notes_general: 'Muscle mass and diet can affect creatinine levels.',
    valid_units: [
      { id: 4, name: 'milligrams per deciliter', symbol: 'mg/dL', is_base_unit: true },
    ],
    common_populations: ['adult_male', 'adult_female'],
  };

  describe('Information sections rendering', () => {
    it('should render "What This Test Measures" section', () => {
      render(<TestInfoTab test={mockTestComplete} />);
      
      expect(screen.getByText('What This Test Measures')).toBeInTheDocument();
    });

    it('should render "Clinical Uses" section', () => {
      render(<TestInfoTab test={mockTestComplete} />);
      
      expect(screen.getByText('Clinical Uses')).toBeInTheDocument();
    });

    it('should render "Factors That Can Affect Results" section', () => {
      render(<TestInfoTab test={mockTestComplete} />);
      
      expect(screen.getByText('Factors That Can Affect Results')).toBeInTheDocument();
    });

    it('should render "When to Consult a Healthcare Provider" section', () => {
      render(<TestInfoTab test={mockTestComplete} />);
      
      expect(screen.getByText('When to Consult a Healthcare Provider')).toBeInTheDocument();
    });

    it('should render all four main sections together', () => {
      render(<TestInfoTab test={mockTestComplete} />);
      
      expect(screen.getByText('What This Test Measures')).toBeInTheDocument();
      expect(screen.getByText('Clinical Uses')).toBeInTheDocument();
      expect(screen.getByText('Factors That Can Affect Results')).toBeInTheDocument();
      expect(screen.getByText('When to Consult a Healthcare Provider')).toBeInTheDocument();
    });
  });

  describe('Test description display (Requirement 6.2)', () => {
    it('should display test description when provided', () => {
      render(<TestInfoTab test={mockTestComplete} />);
      
      expect(screen.getByText(/Measures the amount of glucose \(sugar\) in your blood/)).toBeInTheDocument();
    });

    it('should display fallback message when description is null', () => {
      render(<TestInfoTab test={mockTestMinimal} />);
      
      expect(screen.getByText('No description available for this test.')).toBeInTheDocument();
    });

    it('should display different descriptions for different tests', () => {
      const { rerender } = render(<TestInfoTab test={mockTestComplete} />);
      expect(screen.getByText(/glucose \(sugar\)/)).toBeInTheDocument();
      
      rerender(<TestInfoTab test={mockTestKidney} />);
      expect(screen.getByText(/creatinine levels in blood to assess kidney function/)).toBeInTheDocument();
    });
  });

  describe('Clinical uses display (Requirement 6.3)', () => {
    it('should display clinical uses heading', () => {
      render(<TestInfoTab test={mockTestComplete} />);
      
      expect(screen.getByText('Clinical Uses')).toBeInTheDocument();
    });

    it('should display body system in clinical uses when provided', () => {
      render(<TestInfoTab test={mockTestComplete} />);
      
      expect(screen.getByText(/related to Metabolic/)).toBeInTheDocument();
    });

    it('should display generic body system text when body_system is null', () => {
      render(<TestInfoTab test={mockTestMinimal} />);
      
      expect(screen.getByText(/related to various body systems/)).toBeInTheDocument();
    });

    it('should display standard clinical use bullets', () => {
      render(<TestInfoTab test={mockTestComplete} />);
      
      expect(screen.getByText(/Screen for and diagnose medical conditions/)).toBeInTheDocument();
      expect(screen.getByText(/Monitor treatment effectiveness and disease progression/)).toBeInTheDocument();
      expect(screen.getByText(/Assess overall health status during routine check-ups/)).toBeInTheDocument();
      expect(screen.getByText(/Evaluate symptoms that may indicate underlying health issues/)).toBeInTheDocument();
    });

    it('should display different body systems for different tests', () => {
      const { rerender } = render(<TestInfoTab test={mockTestComplete} />);
      expect(screen.getByText(/Metabolic/)).toBeInTheDocument();
      
      rerender(<TestInfoTab test={mockTestKidney} />);
      expect(screen.getByText(/Kidney Function/)).toBeInTheDocument();
    });
  });

  describe('Factors affecting results display (Requirement 6.4)', () => {
    it('should display factors heading', () => {
      render(<TestInfoTab test={mockTestComplete} />);
      
      expect(screen.getByText('Factors That Can Affect Results')).toBeInTheDocument();
    });

    it('should display test-specific factors when notes_general is provided', () => {
      render(<TestInfoTab test={mockTestComplete} />);
      
      expect(screen.getByText(/Fasting is typically required for 8-12 hours/)).toBeInTheDocument();
    });

    it('should display generic factors when notes_general is null', () => {
      render(<TestInfoTab test={mockTestMinimal} />);
      
      expect(screen.getByText(/Various factors can affect test results including diet, medications, time of day/)).toBeInTheDocument();
    });

    it('should display standard factor bullets', () => {
      render(<TestInfoTab test={mockTestComplete} />);
      
      expect(screen.getByText(/Recent food or beverage intake \(fasting vs\. non-fasting\)/)).toBeInTheDocument();
      expect(screen.getByText(/Physical activity levels before the test/)).toBeInTheDocument();
      expect(screen.getByText(/Medications and supplements you are taking/)).toBeInTheDocument();
      expect(screen.getByText(/Stress, illness, or recent medical procedures/)).toBeInTheDocument();
      expect(screen.getByText(/Time of day when the sample was collected/)).toBeInTheDocument();
      expect(screen.getByText(/Laboratory methods and equipment variations/)).toBeInTheDocument();
    });

    it('should display different factors for different tests', () => {
      const { rerender } = render(<TestInfoTab test={mockTestComplete} />);
      expect(screen.getByText(/Fasting is typically required/)).toBeInTheDocument();
      
      rerender(<TestInfoTab test={mockTestKidney} />);
      expect(screen.getByText(/Muscle mass and diet can affect creatinine levels/)).toBeInTheDocument();
    });
  });

  describe('Consultation guidance display (Requirement 6.5)', () => {
    it('should display consultation heading', () => {
      render(<TestInfoTab test={mockTestComplete} />);
      
      expect(screen.getByText('When to Consult a Healthcare Provider')).toBeInTheDocument();
    });

    it('should display consultation guidance introduction', () => {
      render(<TestInfoTab test={mockTestComplete} />);
      
      expect(screen.getByText(/You should consult with a qualified healthcare provider if:/)).toBeInTheDocument();
    });

    it('should display consultation guidance bullets', () => {
      render(<TestInfoTab test={mockTestComplete} />);
      
      expect(screen.getByText(/Your test results are outside the reference range/)).toBeInTheDocument();
      expect(screen.getByText(/You have symptoms that concern you, regardless of test results/)).toBeInTheDocument();
      expect(screen.getByText(/You have questions about what your results mean for your health/)).toBeInTheDocument();
      expect(screen.getByText(/You need guidance on lifestyle changes or treatment options/)).toBeInTheDocument();
      expect(screen.getByText(/Your results have changed significantly from previous tests/)).toBeInTheDocument();
      expect(screen.getByText(/You are taking medications that may affect these test results/)).toBeInTheDocument();
    });

    it('should display reminder about healthcare provider interpretation', () => {
      render(<TestInfoTab test={mockTestComplete} />);
      
      expect(screen.getByText(/Only a qualified healthcare provider can interpret your test results/)).toBeInTheDocument();
    });
  });

  describe('Educational disclaimers (Requirement 6.5)', () => {
    it('should display educational disclaimer heading', () => {
      render(<TestInfoTab test={mockTestComplete} />);
      
      expect(screen.getByText('EDUCATIONAL INFORMATION ONLY')).toBeInTheDocument();
    });

    it('should display disclaimer about educational purposes', () => {
      render(<TestInfoTab test={mockTestComplete} />);
      
      expect(screen.getByText(/This information is provided for educational purposes only/)).toBeInTheDocument();
    });

    it('should display disclaimer about not being medical advice', () => {
      render(<TestInfoTab test={mockTestComplete} />);
      
      expect(screen.getByText(/not a substitute for professional medical advice, diagnosis, or treatment/)).toBeInTheDocument();
    });

    it('should display disclaimer about seeking physician advice', () => {
      render(<TestInfoTab test={mockTestComplete} />);
      
      expect(screen.getByText(/Always seek the advice of your physician or other qualified health provider/)).toBeInTheDocument();
    });

    it('should display disclaimer about not disregarding medical advice', () => {
      render(<TestInfoTab test={mockTestComplete} />);
      
      expect(screen.getByText(/Never disregard professional medical advice or delay in seeking it/)).toBeInTheDocument();
    });

    it('should display disclaimer for test with minimal data', () => {
      render(<TestInfoTab test={mockTestMinimal} />);
      
      expect(screen.getByText('EDUCATIONAL INFORMATION ONLY')).toBeInTheDocument();
      expect(screen.getByText(/educational purposes only/)).toBeInTheDocument();
    });

    it('should display disclaimer for any test', () => {
      const { rerender } = render(<TestInfoTab test={mockTestComplete} />);
      expect(screen.getByText('EDUCATIONAL INFORMATION ONLY')).toBeInTheDocument();
      
      rerender(<TestInfoTab test={mockTestKidney} />);
      expect(screen.getByText('EDUCATIONAL INFORMATION ONLY')).toBeInTheDocument();
      
      rerender(<TestInfoTab test={mockTestMinimal} />);
      expect(screen.getByText('EDUCATIONAL INFORMATION ONLY')).toBeInTheDocument();
    });
  });

  describe('Content completeness', () => {
    it('should display all required content for complete test data', () => {
      const { container } = render(<TestInfoTab test={mockTestComplete} />);
      
      // All sections present
      expect(screen.getByText('What This Test Measures')).toBeInTheDocument();
      expect(screen.getByText('Clinical Uses')).toBeInTheDocument();
      expect(screen.getByText('Factors That Can Affect Results')).toBeInTheDocument();
      expect(screen.getByText('When to Consult a Healthcare Provider')).toBeInTheDocument();
      
      // Test-specific content
      expect(container.textContent).toContain('glucose');
      expect(container.textContent).toContain('Metabolic');
      expect(container.textContent).toContain('Fasting');
      
      // Disclaimer
      expect(screen.getByText('EDUCATIONAL INFORMATION ONLY')).toBeInTheDocument();
    });

    it('should display all required content for minimal test data', () => {
      const { container } = render(<TestInfoTab test={mockTestMinimal} />);
      
      // All sections present
      expect(screen.getByText('What This Test Measures')).toBeInTheDocument();
      expect(screen.getByText('Clinical Uses')).toBeInTheDocument();
      expect(screen.getByText('Factors That Can Affect Results')).toBeInTheDocument();
      expect(screen.getByText('When to Consult a Healthcare Provider')).toBeInTheDocument();
      
      // Fallback content
      expect(container.textContent).toContain('No description available');
      expect(container.textContent).toContain('various body systems');
      expect(container.textContent).toContain('Various factors can affect test results');
      
      // Disclaimer
      expect(screen.getByText('EDUCATIONAL INFORMATION ONLY')).toBeInTheDocument();
    });
  });

  describe('Icons and visual elements', () => {
    it('should render section icons', () => {
      const { container } = render(<TestInfoTab test={mockTestComplete} />);
      
      // Check that SVG icons are present (MUI icons render as SVG)
      const svgIcons = container.querySelectorAll('svg');
      expect(svgIcons.length).toBeGreaterThan(0);
    });

    it('should render dividers between sections', () => {
      const { container } = render(<TestInfoTab test={mockTestComplete} />);
      
      // MUI Divider renders as hr element
      const dividers = container.querySelectorAll('hr');
      expect(dividers.length).toBeGreaterThan(0);
    });

    it('should render alert boxes for disclaimers', () => {
      render(<TestInfoTab test={mockTestComplete} />);
      
      // Should have at least 1 alert for the disclaimer (info box in consultation has role="note")
      const alerts = screen.getAllByRole('alert');
      expect(alerts.length).toBeGreaterThanOrEqual(1);
    });

    it('should render info alert in consultation section', () => {
      render(<TestInfoTab test={mockTestComplete} />);
      
      const alerts = screen.getAllByRole('note');
      expect(alerts.length).toBeGreaterThan(0);
    });
  });

  describe('Accessibility', () => {
    it('should have proper heading structure', () => {
      render(<TestInfoTab test={mockTestComplete} />);
      
      // All section headings should be h3 (component="h3")
      const headings = [
        'What This Test Measures',
        'Clinical Uses',
        'Factors That Can Affect Results',
        'When to Consult a Healthcare Provider',
      ];
      
      headings.forEach(heading => {
        expect(screen.getByText(heading)).toBeInTheDocument();
      });
    });

    it('should have aria-hidden on decorative icons', () => {
      const { container } = render(<TestInfoTab test={mockTestComplete} />);
      
      // Check that some icons have aria-hidden attribute
      const iconsWithAriaHidden = container.querySelectorAll('[aria-hidden="true"]');
      expect(iconsWithAriaHidden.length).toBeGreaterThan(0);
    });

    it('should have proper role for disclaimer alert', () => {
      render(<TestInfoTab test={mockTestComplete} />);
      
      const disclaimerAlert = screen.getByRole('alert', { name: /Educational disclaimer/i });
      expect(disclaimerAlert).toBeInTheDocument();
    });

    it('should have proper role for info note', () => {
      render(<TestInfoTab test={mockTestComplete} />);
      
      const infoNote = screen.getByRole('note');
      expect(infoNote).toBeInTheDocument();
    });
  });

  describe('Edge cases', () => {
    it('should handle very long test names', () => {
      const testWithLongName: TestDetail = {
        ...mockTestComplete,
        name: 'Very Long Test Name That Should Still Display Correctly Without Breaking Layout',
      };
      
      render(<TestInfoTab test={testWithLongName} />);
      
      // Should render without errors
      expect(screen.getByText('What This Test Measures')).toBeInTheDocument();
    });

    it('should handle very long descriptions', () => {
      const longDescription = 'This is a very long description that contains a lot of information about the test and what it measures. It should still display correctly even though it is quite lengthy and contains multiple sentences with detailed explanations about the medical test and its purposes.';
      
      const testWithLongDescription: TestDetail = {
        ...mockTestComplete,
        description: longDescription,
      };
      
      render(<TestInfoTab test={testWithLongDescription} />);
      
      expect(screen.getByText(longDescription)).toBeInTheDocument();
    });

    it('should handle very long notes_general', () => {
      const longNotes = 'These are very long notes about factors that can affect the test results. They include many different factors such as diet, medications, time of day, stress levels, physical activity, and many other considerations that should be taken into account when interpreting test results.';
      
      const testWithLongNotes: TestDetail = {
        ...mockTestComplete,
        notes_general: longNotes,
      };
      
      render(<TestInfoTab test={testWithLongNotes} />);
      
      expect(screen.getByText(longNotes)).toBeInTheDocument();
    });

    it('should handle empty string values', () => {
      const testWithEmptyStrings: TestDetail = {
        ...mockTestComplete,
        description: '',
        body_system: '',
        notes_general: '',
      };
      
      render(<TestInfoTab test={testWithEmptyStrings} />);
      
      // Should still render all sections
      expect(screen.getByText('What This Test Measures')).toBeInTheDocument();
      expect(screen.getByText('Clinical Uses')).toBeInTheDocument();
      expect(screen.getByText('Factors That Can Affect Results')).toBeInTheDocument();
      expect(screen.getByText('When to Consult a Healthcare Provider')).toBeInTheDocument();
    });

    it('should handle special characters in test data', () => {
      const testWithSpecialChars: TestDetail = {
        ...mockTestComplete,
        description: 'Test with special chars: <>&"\'',
        body_system: 'System & Function',
        notes_general: 'Notes with "quotes" and \'apostrophes\'',
      };
      
      render(<TestInfoTab test={testWithSpecialChars} />);
      
      // Should render without errors
      expect(screen.getByText('What This Test Measures')).toBeInTheDocument();
    });
  });

  describe('Responsive design elements', () => {
    it('should render with responsive styling', () => {
      const { container } = render(<TestInfoTab test={mockTestComplete} />);
      
      // Component should render successfully
      expect(container.firstChild).toBeInTheDocument();
    });

    it('should render all content in a single container', () => {
      const { container } = render(<TestInfoTab test={mockTestComplete} />);
      
      // Should have a main Box container
      expect(container.firstChild).toBeInTheDocument();
    });
  });
});
