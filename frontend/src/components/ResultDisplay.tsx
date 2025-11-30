import { Box, Typography, Chip, Alert, Divider } from '@mui/material';
import CheckCircleIcon from '@mui/icons-material/CheckCircle';
import WarningIcon from '@mui/icons-material/Warning';
import ErrorIcon from '@mui/icons-material/Error';
import type { EvaluationResult } from '../types/api';

interface ResultDisplayProps {
  result: EvaluationResult;
}

export const ResultDisplay = ({ result }: ResultDisplayProps) => {
  // Determine color and icon based on status
  const getStatusColor = (): 'success' | 'warning' | 'error' => {
    if (result.status === 'within') {
      return 'success';
    }
    // Use severity to determine warning vs error for out-of-range values
    if (result.status_severity === 'significant') {
      return 'error';
    }
    return 'warning';
  };

  const getStatusIcon = () => {
    const color = getStatusColor();
    if (color === 'success') {
      return <CheckCircleIcon fontSize="inherit" />;
    }
    if (color === 'error') {
      return <ErrorIcon fontSize="inherit" />;
    }
    return <WarningIcon fontSize="inherit" />;
  };

  const getStatusLabel = (): string => {
    if (result.status === 'within') {
      return 'Within Range';
    }
    if (result.status === 'below') {
      return 'Below Range';
    }
    return 'Above Range';
  };

  const formatRangeValue = (value: number | null): string => {
    if (value === null) {
      return 'N/A';
    }
    return value.toFixed(2);
  };

  return (
    <Box sx={{ p: { xs: 3, sm: 4 } }}>
      {/* Test Name Header */}
      <Typography 
        variant="h5" 
        component="h2" 
        gutterBottom
        sx={{ 
          fontSize: { xs: '1.25rem', sm: '1.5rem' },
          fontWeight: 600,
          color: 'primary.main',
          mb: 2
        }}
      >
        {result.test_name} Results
      </Typography>

        <Divider sx={{ my: { xs: 2, sm: 3 } }} />

        {/* User Value Display */}
        <Box sx={{ mb: { xs: 3, sm: 4 } }}>
          <Typography 
            variant="body2" 
            color="text.secondary" 
            gutterBottom
            sx={{ 
              fontWeight: 500,
              textTransform: 'uppercase',
              letterSpacing: '0.5px',
              fontSize: '0.75rem'
            }}
          >
            Your Value
          </Typography>
          <Typography 
            variant="h4" 
            component="div" 
            sx={{ 
              fontWeight: 700,
              fontSize: { xs: '1.75rem', sm: '2.125rem' },
              color: 'text.primary'
            }}
          >
            {result.user_value.toFixed(2)} {result.user_unit}
          </Typography>
        </Box>

        {/* Reference Range Display */}
        <Box sx={{ mb: { xs: 3, sm: 4 } }}>
          <Typography 
            variant="body2" 
            color="text.secondary" 
            gutterBottom
            sx={{ 
              fontWeight: 500,
              textTransform: 'uppercase',
              letterSpacing: '0.5px',
              fontSize: '0.75rem'
            }}
          >
            Reference Range
          </Typography>
          <Typography 
            variant="h6" 
            component="div"
            sx={{ 
              fontWeight: 600,
              fontSize: { xs: '1.125rem', sm: '1.25rem' },
              mb: 1
            }}
          >
            {formatRangeValue(result.reference_range.min_value)} -{' '}
            {formatRangeValue(result.reference_range.max_value)}{' '}
            {result.reference_range.unit}
          </Typography>
          <Typography 
            variant="caption" 
            color="text.secondary"
            sx={{ display: 'block', mb: 0.5, fontSize: '0.875rem' }}
          >
            Population: {result.reference_range.population_tag}
          </Typography>
          {result.reference_range.source_reference && (
            <Typography 
              variant="caption" 
              color="text.secondary" 
              sx={{ display: 'block', fontSize: '0.875rem' }}
            >
              Source: {result.reference_range.source_reference}
            </Typography>
          )}
        </Box>

        {/* Status Chip */}
        <Box sx={{ mb: { xs: 3, sm: 4 } }}>
          <Chip
            icon={getStatusIcon()}
            label={getStatusLabel()}
            color={getStatusColor()}
            size="medium"
            aria-label={`Status: ${getStatusLabel()}`}
            sx={{ 
              fontSize: { xs: '1rem', sm: '1.125rem' },
              py: { xs: 2.5, sm: 3 },
              px: { xs: 1.5, sm: 2 },
              height: 'auto',
              fontWeight: 600,
              '& .MuiChip-icon': {
                fontSize: { xs: '1.25rem', sm: '1.5rem' }
              }
            }}
          />
        </Box>

        <Divider sx={{ my: { xs: 3, sm: 4 } }} />

        {/* Interpretation Text */}
        <Box sx={{ mb: { xs: 3, sm: 4 } }}>
          <Typography 
            variant="h6" 
            gutterBottom
            sx={{ 
              fontSize: { xs: '1.125rem', sm: '1.25rem' },
              fontWeight: 600,
              mb: 2
            }}
          >
            Interpretation
          </Typography>
          <Typography 
            variant="body1" 
            paragraph
            sx={{ 
              fontSize: { xs: '0.95rem', sm: '1rem' },
              lineHeight: 1.7,
              mb: 2
            }}
          >
            {result.interpretation.summary}
          </Typography>
          {result.interpretation.detailed_text && (
            <Typography 
              variant="body2" 
              color="text.secondary" 
              paragraph
              sx={{ 
                fontSize: { xs: '0.875rem', sm: '0.95rem' },
                lineHeight: 1.6
              }}
            >
              {result.interpretation.detailed_text}
            </Typography>
          )}
          {result.interpretation.severity_flag === 'critical_seek_help' && (
            <Alert 
              severity="error" 
              sx={{ mt: 2 }}
              icon={<WarningIcon fontSize="large" />}
              role="alert"
            >
              <Typography variant="body2" fontWeight="bold">
                This value is significantly outside the typical range. Please
                consult with a healthcare provider as soon as possible.
              </Typography>
            </Alert>
          )}
        </Box>

        {/* Prominent Disclaimer Box - Requirements 3.4, 5.1 */}
        <Alert
          severity="error"
          variant="outlined"
          icon={<WarningIcon sx={{ fontSize: { xs: '1.5rem', sm: '1.75rem' } }} />}
          role="alert"
          aria-label="Important medical disclaimer"
          sx={{
            borderColor: 'error.main',
            borderWidth: { xs: 2, sm: 3 },
            borderStyle: 'solid',
            backgroundColor: '#ffebee',
            boxShadow: '0 4px 12px rgba(198, 40, 40, 0.15)',
            p: { xs: 2, sm: 3 },
            '& .MuiAlert-icon': {
              color: 'error.main',
              fontSize: { xs: '1.5rem', sm: '1.75rem' },
            },
            '& .MuiAlert-message': {
              width: '100%',
              py: 0.5
            },
          }}
        >
          <Typography 
            variant="body2" 
            fontWeight="bold" 
            gutterBottom
            sx={{ 
              fontSize: { xs: '0.95rem', sm: '1rem' },
              color: 'error.dark',
              textTransform: 'uppercase',
              letterSpacing: '0.5px'
            }}
          >
            ⚠️ IMPORTANT DISCLAIMER
          </Typography>
          <Typography 
            variant="body2"
            sx={{ 
              fontSize: { xs: '0.875rem', sm: '0.95rem' },
              lineHeight: 1.6,
              color: 'text.primary'
            }}
          >
            {result.disclaimer}
          </Typography>
        </Alert>
    </Box>
  );
};
