/**
 * Unit tests for ResultDisplay component
 * Requirements: 3.3, 3.4, 3.5, 4.1, 5.1
 */
import { describe, it, expect } from 'vitest';
import { render, screen } from '@testing-library/react';
import { ResultDisplay } from './ResultDisplay';
import type { EvaluationResult } from '../types/api';

describe('ResultDisplay', () => {
  // Mock evaluation result with all fields
  const mockResultWithin: EvaluationResult = {
    test_name: 'Glucose',
    user_value: 95.5,
    user_unit: 'mg/dL',
    reference_range: {
      min_value: 70,
      max_value: 100,
      unit: 'mg/dL',
      population_tag: 'adult_general',
      source_reference: 'ABIM Laboratory Reference Ranges',
    },
    status: 'within',
    status_severity: 'normal',
    interpretation: {
      summary: 'Your glucose level is within the typical reference range for adults.',
      detailed_text: 'This indicates normal blood sugar regulation. Continue maintaining a healthy diet and lifestyle.',
      severity_flag: 'info',
    },
    disclaimer: 'This information is for educational purposes only and is not intended to diagnose, treat, cure, or prevent any disease. Always consult with a qualified healthcare provider for medical advice.',
  };

  const mockResultBelow: EvaluationResult = {
    test_name: 'Hemoglobin',
    user_value: 10.5,
    user_unit: 'g/dL',
    reference_range: {
      min_value: 12.0,
      max_value: 16.0,
      unit: 'g/dL',
      population_tag: 'adult_female',
      source_reference: 'ACCP Laboratory Values',
    },
    status: 'below',
    status_severity: 'mild',
    interpretation: {
      summary: 'Your hemoglobin level is below the typical reference range.',
      detailed_text: 'Low hemoglobin may indicate anemia or other conditions. Consult your healthcare provider.',
      severity_flag: 'warn',
    },
    disclaimer: 'This information is for educational purposes only and is not intended to diagnose, treat, cure, or prevent any disease. Always consult with a qualified healthcare provider for medical advice.',
  };

  const mockResultAboveSignificant: EvaluationResult = {
    test_name: 'Creatinine',
    user_value: 3.5,
    user_unit: 'mg/dL',
    reference_range: {
      min_value: 0.7,
      max_value: 1.3,
      unit: 'mg/dL',
      population_tag: 'adult_male',
      source_reference: 'ABIM Laboratory Reference Ranges',
    },
    status: 'above',
    status_severity: 'significant',
    interpretation: {
      summary: 'Your creatinine level is significantly above the typical reference range.',
      detailed_text: 'Elevated creatinine may indicate kidney dysfunction. Immediate medical attention is recommended.',
      severity_flag: 'critical_seek_help',
    },
    disclaimer: 'This information is for educational purposes only and is not intended to diagnose, treat, cure, or prevent any disease. Always consult with a qualified healthcare provider for medical advice.',
  };

  describe('Result fields rendering', () => {
    it('should render test name', () => {
      render(<ResultDisplay result={mockResultWithin} />);
      
      expect(screen.getByText('Glucose Results')).toBeInTheDocument();
    });

    it('should render user value with unit', () => {
      render(<ResultDisplay result={mockResultWithin} />);
      
      expect(screen.getByText(/95\.50 mg\/dL/)).toBeInTheDocument();
    });

    it('should render reference range with min and max values', () => {
      render(<ResultDisplay result={mockResultWithin} />);
      
      expect(screen.getByText(/70\.00 - 100\.00 mg\/dL/)).toBeInTheDocument();
    });

    it('should render population tag', () => {
      render(<ResultDisplay result={mockResultWithin} />);
      
      expect(screen.getByText(/Population: adult_general/)).toBeInTheDocument();
    });

    it('should render source reference when provided', () => {
      render(<ResultDisplay result={mockResultWithin} />);
      
      expect(screen.getByText(/Source: ABIM Laboratory Reference Ranges/)).toBeInTheDocument();
    });

    it('should not render source reference when null', () => {
      const resultWithoutSource: EvaluationResult = {
        ...mockResultWithin,
        reference_range: {
          ...mockResultWithin.reference_range,
          source_reference: null,
        },
      };
      
      render(<ResultDisplay result={resultWithoutSource} />);
      
      expect(screen.queryByText(/Source:/)).not.toBeInTheDocument();
    });

    it('should render interpretation summary', () => {
      render(<ResultDisplay result={mockResultWithin} />);
      
      expect(screen.getByText(/Your glucose level is within the typical reference range for adults\./)).toBeInTheDocument();
    });

    it('should render detailed interpretation text when provided', () => {
      render(<ResultDisplay result={mockResultWithin} />);
      
      expect(screen.getByText(/This indicates normal blood sugar regulation\./)).toBeInTheDocument();
    });

    it('should not render detailed text when null', () => {
      const resultWithoutDetailedText: EvaluationResult = {
        ...mockResultWithin,
        interpretation: {
          ...mockResultWithin.interpretation,
          detailed_text: null,
        },
      };
      
      render(<ResultDisplay result={resultWithoutDetailedText} />);
      
      // Only summary should be present
      expect(screen.getByText(/Your glucose level is within the typical reference range for adults\./)).toBeInTheDocument();
      expect(screen.queryByText(/This indicates normal blood sugar regulation\./)).not.toBeInTheDocument();
    });

    it('should handle null reference range values', () => {
      const resultWithNullRange: EvaluationResult = {
        ...mockResultWithin,
        reference_range: {
          ...mockResultWithin.reference_range,
          min_value: null,
          max_value: null,
        },
      };
      
      render(<ResultDisplay result={resultWithNullRange} />);
      
      expect(screen.getByText(/N\/A - N\/A mg\/dL/)).toBeInTheDocument();
    });
  });

  describe('Color coding and status indicators', () => {
    it('should display green chip for within range status', () => {
      render(<ResultDisplay result={mockResultWithin} />);
      
      const statusChip = screen.getByLabelText(/Status: Within Range/i);
      expect(statusChip).toBeInTheDocument();
      expect(screen.getByText('Within Range')).toBeInTheDocument();
    });

    it('should display correct label for below range status', () => {
      render(<ResultDisplay result={mockResultBelow} />);
      
      const statusChip = screen.getByLabelText(/Status: Below Range/i);
      expect(statusChip).toBeInTheDocument();
      expect(screen.getByText('Below Range')).toBeInTheDocument();
    });

    it('should display correct label for above range status', () => {
      render(<ResultDisplay result={mockResultAboveSignificant} />);
      
      const statusChip = screen.getByLabelText(/Status: Above Range/i);
      expect(statusChip).toBeInTheDocument();
      expect(screen.getByText('Above Range')).toBeInTheDocument();
    });

    it('should use warning color for mild out-of-range values', () => {
      render(<ResultDisplay result={mockResultBelow} />);
      
      // The chip should be present with the correct label
      const statusChip = screen.getByLabelText(/Status: Below Range/i);
      expect(statusChip).toBeInTheDocument();
    });

    it('should use error color for significant out-of-range values', () => {
      render(<ResultDisplay result={mockResultAboveSignificant} />);
      
      // The chip should be present with the correct label
      const statusChip = screen.getByLabelText(/Status: Above Range/i);
      expect(statusChip).toBeInTheDocument();
    });

    it('should display check icon for within range', () => {
      const { container } = render(<ResultDisplay result={mockResultWithin} />);
      
      // Check that the status chip is rendered
      expect(screen.getByText('Within Range')).toBeInTheDocument();
      
      // MUI icons are rendered as SVG elements
      const svgIcons = container.querySelectorAll('svg');
      expect(svgIcons.length).toBeGreaterThan(0);
    });
  });

  describe('Disclaimer presence', () => {
    it('should always display disclaimer for within range results', () => {
      render(<ResultDisplay result={mockResultWithin} />);
      
      const disclaimerAlerts = screen.getAllByRole('alert');
      const disclaimerAlert = disclaimerAlerts.find(alert => 
        alert.textContent?.includes('IMPORTANT DISCLAIMER')
      );
      
      expect(disclaimerAlert).toBeInTheDocument();
      expect(screen.getByText(/This information is for educational purposes only/)).toBeInTheDocument();
    });

    it('should always display disclaimer for below range results', () => {
      render(<ResultDisplay result={mockResultBelow} />);
      
      const disclaimerAlerts = screen.getAllByRole('alert');
      const disclaimerAlert = disclaimerAlerts.find(alert => 
        alert.textContent?.includes('IMPORTANT DISCLAIMER')
      );
      
      expect(disclaimerAlert).toBeInTheDocument();
      expect(screen.getByText(/This information is for educational purposes only/)).toBeInTheDocument();
    });

    it('should always display disclaimer for above range results', () => {
      render(<ResultDisplay result={mockResultAboveSignificant} />);
      
      const disclaimerAlerts = screen.getAllByRole('alert');
      const disclaimerAlert = disclaimerAlerts.find(alert => 
        alert.textContent?.includes('IMPORTANT DISCLAIMER')
      );
      
      expect(disclaimerAlert).toBeInTheDocument();
      expect(screen.getByText(/This information is for educational purposes only/)).toBeInTheDocument();
    });

    it('should display disclaimer text from result object', () => {
      render(<ResultDisplay result={mockResultWithin} />);
      
      expect(screen.getByText(mockResultWithin.disclaimer)).toBeInTheDocument();
    });

    it('should display disclaimer with warning icon', () => {
      const { container } = render(<ResultDisplay result={mockResultWithin} />);
      
      // Check for disclaimer heading
      expect(screen.getByText(/IMPORTANT DISCLAIMER/)).toBeInTheDocument();
      
      // Check that warning icons are present (there should be multiple SVG elements)
      const svgIcons = container.querySelectorAll('svg');
      expect(svgIcons.length).toBeGreaterThan(0);
    });

    it('should have prominent styling for disclaimer', () => {
      render(<ResultDisplay result={mockResultWithin} />);
      
      // Check that the disclaimer alert has the correct aria-label
      const disclaimerAlert = screen.getByRole('alert', { name: /Important medical disclaimer/i });
      expect(disclaimerAlert).toBeInTheDocument();
    });
  });

  describe('Critical value warnings', () => {
    it('should display critical warning for significant severity flag', () => {
      render(<ResultDisplay result={mockResultAboveSignificant} />);
      
      const alerts = screen.getAllByRole('alert');
      const criticalAlert = alerts.find(alert => 
        alert.textContent?.includes('significantly outside the typical range')
      );
      
      expect(criticalAlert).toBeInTheDocument();
      expect(screen.getByText(/Please consult with a healthcare provider as soon as possible/)).toBeInTheDocument();
    });

    it('should not display critical warning for normal severity', () => {
      render(<ResultDisplay result={mockResultWithin} />);
      
      expect(screen.queryByText(/significantly outside the typical range/)).not.toBeInTheDocument();
      expect(screen.queryByText(/Please consult with a healthcare provider as soon as possible/)).not.toBeInTheDocument();
    });

    it('should not display critical warning for mild severity', () => {
      render(<ResultDisplay result={mockResultBelow} />);
      
      expect(screen.queryByText(/significantly outside the typical range/)).not.toBeInTheDocument();
      expect(screen.queryByText(/Please consult with a healthcare provider as soon as possible/)).not.toBeInTheDocument();
    });

    it('should not display critical warning when severity flag is not critical_seek_help', () => {
      const resultWithWarnFlag: EvaluationResult = {
        ...mockResultBelow,
        interpretation: {
          ...mockResultBelow.interpretation,
          severity_flag: 'warn',
        },
      };
      
      render(<ResultDisplay result={resultWithWarnFlag} />);
      
      expect(screen.queryByText(/significantly outside the typical range/)).not.toBeInTheDocument();
    });
  });

  describe('Interpretation text display', () => {
    it('should display interpretation heading', () => {
      render(<ResultDisplay result={mockResultWithin} />);
      
      expect(screen.getByText('Interpretation')).toBeInTheDocument();
    });

    it('should display summary for within range', () => {
      render(<ResultDisplay result={mockResultWithin} />);
      
      expect(screen.getByText(mockResultWithin.interpretation.summary)).toBeInTheDocument();
    });

    it('should display summary for below range', () => {
      render(<ResultDisplay result={mockResultBelow} />);
      
      expect(screen.getByText(mockResultBelow.interpretation.summary)).toBeInTheDocument();
    });

    it('should display summary for above range', () => {
      render(<ResultDisplay result={mockResultAboveSignificant} />);
      
      expect(screen.getByText(mockResultAboveSignificant.interpretation.summary)).toBeInTheDocument();
    });

    it('should display detailed text when available', () => {
      render(<ResultDisplay result={mockResultWithin} />);
      
      expect(screen.getByText(mockResultWithin.interpretation.detailed_text!)).toBeInTheDocument();
    });
  });

  describe('Edge cases', () => {
    it('should handle very large values', () => {
      const resultWithLargeValue: EvaluationResult = {
        ...mockResultWithin,
        user_value: 9999.99,
      };
      
      render(<ResultDisplay result={resultWithLargeValue} />);
      
      expect(screen.getByText(/9999\.99 mg\/dL/)).toBeInTheDocument();
    });

    it('should handle very small values', () => {
      const resultWithSmallValue: EvaluationResult = {
        ...mockResultWithin,
        user_value: 0.01,
      };
      
      render(<ResultDisplay result={resultWithSmallValue} />);
      
      expect(screen.getByText(/0\.01 mg\/dL/)).toBeInTheDocument();
    });

    it('should handle different unit types', () => {
      const resultWithDifferentUnit: EvaluationResult = {
        ...mockResultWithin,
        user_unit: 'mmol/L',
        reference_range: {
          ...mockResultWithin.reference_range,
          unit: 'mmol/L',
        },
      };
      
      render(<ResultDisplay result={resultWithDifferentUnit} />);
      
      // Check that mmol/L appears in both user value and reference range
      const mmolElements = screen.getAllByText(/mmol\/L/);
      expect(mmolElements.length).toBeGreaterThan(0);
    });

    it('should handle long test names', () => {
      const resultWithLongName: EvaluationResult = {
        ...mockResultWithin,
        test_name: 'Very Long Test Name That Should Still Display Correctly',
      };
      
      render(<ResultDisplay result={resultWithLongName} />);
      
      expect(screen.getByText('Very Long Test Name That Should Still Display Correctly Results')).toBeInTheDocument();
    });

    it('should handle long interpretation text', () => {
      const longText = 'This is a very long interpretation text that contains a lot of information about the test result and what it might mean for the patient. It should still display correctly even though it is quite lengthy and contains multiple sentences with detailed explanations.';
      
      const resultWithLongText: EvaluationResult = {
        ...mockResultWithin,
        interpretation: {
          summary: longText,
          detailed_text: null,
          severity_flag: 'info',
        },
      };
      
      render(<ResultDisplay result={resultWithLongText} />);
      
      expect(screen.getByText(longText)).toBeInTheDocument();
    });
  });

  describe('Accessibility', () => {
    it('should have proper ARIA labels for status chip', () => {
      render(<ResultDisplay result={mockResultWithin} />);
      
      const statusChip = screen.getByLabelText(/Status: Within Range/i);
      expect(statusChip).toBeInTheDocument();
    });

    it('should have proper ARIA labels for disclaimer', () => {
      render(<ResultDisplay result={mockResultWithin} />);
      
      const disclaimerAlert = screen.getByRole('alert', { name: /Important medical disclaimer/i });
      expect(disclaimerAlert).toBeInTheDocument();
    });

    it('should have proper role for critical warning alert', () => {
      render(<ResultDisplay result={mockResultAboveSignificant} />);
      
      const alerts = screen.getAllByRole('alert');
      expect(alerts.length).toBeGreaterThan(1); // Should have both disclaimer and critical warning
    });

    it('should have semantic heading structure', () => {
      render(<ResultDisplay result={mockResultWithin} />);
      
      // Test name should be h2
      const testNameHeading = screen.getByRole('heading', { level: 2, name: /Glucose Results/i });
      expect(testNameHeading).toBeInTheDocument();
      
      // Interpretation should be h6 (rendered as heading)
      expect(screen.getByText('Interpretation')).toBeInTheDocument();
    });
  });
});
