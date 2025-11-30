import { Box, Typography, Alert, Divider } from '@mui/material';
import InfoIcon from '@mui/icons-material/Info';
import ScienceIcon from '@mui/icons-material/Science';
import WarningAmberIcon from '@mui/icons-material/WarningAmber';
import WarningIcon from '@mui/icons-material/Warning';
import LocalHospitalIcon from '@mui/icons-material/LocalHospital';
import type { TestDetail } from '../types/api';

interface TestInfoTabProps {
  test: TestDetail;
}

export const TestInfoTab = ({ test }: TestInfoTabProps) => {
  return (
    <Box sx={{ p: { xs: 3, sm: 4 } }}>
      {/* Test Description Section */}
        <Box sx={{ mb: { xs: 3, sm: 4 } }}>
          <Box 
            sx={{ 
              display: 'flex', 
              alignItems: 'center', 
              mb: 2,
              gap: 1
            }}
          >
            <InfoIcon 
              sx={{ 
                color: 'primary.main',
                fontSize: { xs: '1.25rem', sm: '1.5rem' }
              }} 
              aria-hidden="true"
            />
            <Typography 
              variant="h6" 
              component="h3"
              sx={{ 
                fontSize: { xs: '1.125rem', sm: '1.25rem' },
                fontWeight: 600
              }}
            >
              What This Test Measures
            </Typography>
          </Box>
          <Typography 
            variant="body1" 
            paragraph
            sx={{ 
              fontSize: { xs: '0.95rem', sm: '1rem' },
              lineHeight: 1.7,
              pl: { xs: 0, sm: 4.5 }
            }}
          >
            {test.description || 'No description available for this test.'}
          </Typography>
        </Box>

        <Divider sx={{ my: { xs: 3, sm: 4 } }} />

        {/* Clinical Uses Section */}
        <Box sx={{ mb: { xs: 3, sm: 4 } }}>
          <Box 
            sx={{ 
              display: 'flex', 
              alignItems: 'center', 
              mb: 2,
              gap: 1
            }}
          >
            <ScienceIcon 
              sx={{ 
                color: 'primary.main',
                fontSize: { xs: '1.25rem', sm: '1.5rem' }
              }}
              aria-hidden="true"
            />
            <Typography 
              variant="h6" 
              component="h3"
              sx={{ 
                fontSize: { xs: '1.125rem', sm: '1.25rem' },
                fontWeight: 600
              }}
            >
              Clinical Uses
            </Typography>
          </Box>
          <Typography 
            variant="body1" 
            paragraph
            sx={{ 
              fontSize: { xs: '0.95rem', sm: '1rem' },
              lineHeight: 1.7,
              pl: { xs: 0, sm: 4.5 }
            }}
          >
            This test is commonly used in clinical practice to:
          </Typography>
          <Typography 
            variant="body2" 
            component="div" 
            sx={{ 
              pl: { xs: 2, sm: 6.5 },
              fontSize: { xs: '0.875rem', sm: '0.95rem' },
              lineHeight: 1.8
            }}
          >
            • Screen for and diagnose medical conditions related to {test.body_system || 'various body systems'}
            <br />
            • Monitor treatment effectiveness and disease progression
            <br />
            • Assess overall health status during routine check-ups
            <br />
            • Evaluate symptoms that may indicate underlying health issues
          </Typography>
        </Box>

        <Divider sx={{ my: { xs: 3, sm: 4 } }} />

        {/* Factors Affecting Results Section */}
        <Box sx={{ mb: { xs: 3, sm: 4 } }}>
          <Box 
            sx={{ 
              display: 'flex', 
              alignItems: 'center', 
              mb: 2,
              gap: 1
            }}
          >
            <WarningAmberIcon 
              sx={{ 
                color: 'warning.main',
                fontSize: { xs: '1.25rem', sm: '1.5rem' }
              }}
              aria-hidden="true"
            />
            <Typography 
              variant="h6" 
              component="h3"
              sx={{ 
                fontSize: { xs: '1.125rem', sm: '1.25rem' },
                fontWeight: 600
              }}
            >
              Factors That Can Affect Results
            </Typography>
          </Box>
          <Typography 
            variant="body1" 
            paragraph
            sx={{ 
              fontSize: { xs: '0.95rem', sm: '1rem' },
              lineHeight: 1.7,
              pl: { xs: 0, sm: 4.5 }
            }}
          >
            {test.notes_general || 'Various factors can affect test results including diet, medications, time of day, and individual health conditions.'}
          </Typography>
          <Typography 
            variant="body2" 
            color="text.secondary" 
            paragraph
            sx={{ 
              fontSize: { xs: '0.875rem', sm: '0.95rem' },
              pl: { xs: 0, sm: 4.5 }
            }}
          >
            Additional factors that may influence results include:
          </Typography>
          <Typography 
            variant="body2" 
            component="div" 
            sx={{ 
              pl: { xs: 2, sm: 6.5 },
              fontSize: { xs: '0.875rem', sm: '0.95rem' },
              lineHeight: 1.8
            }} 
            color="text.secondary"
          >
            • Recent food or beverage intake (fasting vs. non-fasting)
            <br />
            • Physical activity levels before the test
            <br />
            • Medications and supplements you are taking
            <br />
            • Stress, illness, or recent medical procedures
            <br />
            • Time of day when the sample was collected
            <br />
            • Laboratory methods and equipment variations
          </Typography>
        </Box>

        <Divider sx={{ my: { xs: 3, sm: 4 } }} />

        {/* When to Consult a Doctor Section */}
        <Box sx={{ mb: { xs: 3, sm: 4 } }}>
          <Box 
            sx={{ 
              display: 'flex', 
              alignItems: 'center', 
              mb: 2,
              gap: 1
            }}
          >
            <LocalHospitalIcon 
              sx={{ 
                color: 'error.main',
                fontSize: { xs: '1.25rem', sm: '1.5rem' }
              }}
              aria-hidden="true"
            />
            <Typography 
              variant="h6" 
              component="h3"
              sx={{ 
                fontSize: { xs: '1.125rem', sm: '1.25rem' },
                fontWeight: 600
              }}
            >
              When to Consult a Healthcare Provider
            </Typography>
          </Box>
          <Typography 
            variant="body1" 
            paragraph
            sx={{ 
              fontSize: { xs: '0.95rem', sm: '1rem' },
              lineHeight: 1.7,
              pl: { xs: 0, sm: 4.5 }
            }}
          >
            You should consult with a qualified healthcare provider if:
          </Typography>
          <Typography 
            variant="body2" 
            component="div" 
            sx={{ 
              pl: { xs: 2, sm: 6.5 },
              fontSize: { xs: '0.875rem', sm: '0.95rem' },
              lineHeight: 1.8
            }}
          >
            • Your test results are outside the reference range
            <br />
            • You have symptoms that concern you, regardless of test results
            <br />
            • You have questions about what your results mean for your health
            <br />
            • You need guidance on lifestyle changes or treatment options
            <br />
            • Your results have changed significantly from previous tests
            <br />
            • You are taking medications that may affect these test results
          </Typography>
          <Alert 
            severity="info" 
            sx={{ 
              mt: 2,
              ml: { xs: 0, sm: 4.5 }
            }}
            role="note"
          >
            <Typography 
              variant="body2"
              sx={{ 
                fontSize: { xs: '0.875rem', sm: '0.95rem' },
                lineHeight: 1.6
              }}
            >
              <strong>Remember:</strong> Only a qualified healthcare provider can interpret your test results in the context of your complete medical history, symptoms, and other diagnostic information.
            </Typography>
          </Alert>
        </Box>

        {/* Educational Disclaimers */}
        <Alert
          severity="warning"
          variant="outlined"
          icon={<WarningIcon sx={{ fontSize: { xs: '1.25rem', sm: '1.5rem' } }} />}
          role="alert"
          aria-label="Educational disclaimer"
          sx={{
            borderColor: 'warning.main',
            borderWidth: { xs: 2, sm: 2 },
            mt: { xs: 3, sm: 4 },
            p: { xs: 2, sm: 2.5 },
            '& .MuiAlert-message': {
              width: '100%'
            }
          }}
        >
          <Typography 
            variant="body2" 
            fontWeight="bold" 
            gutterBottom
            sx={{ 
              fontSize: { xs: '0.95rem', sm: '1rem' },
              textTransform: 'uppercase',
              letterSpacing: '0.5px'
            }}
          >
            EDUCATIONAL INFORMATION ONLY
          </Typography>
          <Typography 
            variant="body2" 
            paragraph
            sx={{ 
              fontSize: { xs: '0.875rem', sm: '0.95rem' },
              lineHeight: 1.6,
              mb: 1.5
            }}
          >
            This information is provided for educational purposes only and should not be used for self-diagnosis or self-treatment. It is not a substitute for professional medical advice, diagnosis, or treatment.
          </Typography>
          <Typography 
            variant="body2"
            sx={{ 
              fontSize: { xs: '0.875rem', sm: '0.95rem' },
              lineHeight: 1.6
            }}
          >
            Always seek the advice of your physician or other qualified health provider with any questions you may have regarding a medical condition. Never disregard professional medical advice or delay in seeking it because of information you have read here.
          </Typography>
        </Alert>
    </Box>
  );
};
