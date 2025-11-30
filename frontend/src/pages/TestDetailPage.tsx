import { useState, useEffect } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import { useForm, Controller } from 'react-hook-form';
import { yupResolver } from '@hookform/resolvers/yup';
import * as yup from 'yup';
import {
  Container,
  Box,
  Typography,
  TextField,
  Button,
  Autocomplete,
  MenuItem,
  CircularProgress,
  Alert,
  Paper,
  Tabs,
  Tab,
} from '@mui/material';
import ArrowBackIcon from '@mui/icons-material/ArrowBack';
import { useTests, useTestById, useEvaluateTest } from '../api/hooks';
import type { TestSummary, UnitInfo, EvaluationRequest, EvaluationResult } from '../types/api';
import { ResultDisplay } from '../components/ResultDisplay';
import { TestInfoTab } from '../components/TestInfoTab';

// Validation schema using Yup
const validationSchema = yup.object({
  test_id: yup
    .number()
    .required('Please select a test')
    .positive('Please select a test'),
  value: yup
    .number()
    .required('Please enter a value')
    .typeError('Please enter a valid number')
    .positive('Value must be positive')
    .test('is-number', 'Please enter a valid number', (value) => {
      return value !== undefined && !isNaN(value);
    }),
  unit_id: yup
    .number()
    .required('Please select a unit')
    .positive('Please select a unit'),
  population: yup.string().default('adult_general'),
});

type FormData = yup.InferType<typeof validationSchema>;

export const TestDetailPage = () => {
  const { testId } = useParams<{ testId: string }>();
  const navigate = useNavigate();
  const [selectedTestId, setSelectedTestId] = useState<number | null>(
    testId ? parseInt(testId, 10) : null
  );
  const [evaluationResult, setEvaluationResult] = useState<EvaluationResult | null>(null);
  const [activeTab, setActiveTab] = useState<number>(0);

  // Fetch all tests for autocomplete
  const { 
    data: allTests, 
    isLoading: isLoadingTests,
    error: allTestsError,
    refetch: refetchAllTests,
  } = useTests();

  // Fetch selected test details
  const {
    data: testDetail,
    isLoading: isLoadingTestDetail,
    error: testDetailError,
    refetch: refetchTestDetail,
  } = useTestById(selectedTestId, selectedTestId !== null);

  // Mutation for evaluation
  const {
    mutate: evaluate,
    isPending: isEvaluating,
    error: evaluationError,
    reset: resetEvaluation,
  } = useEvaluateTest();

  // Form setup with React Hook Form
  const {
    control,
    handleSubmit,
    watch,
    setValue,
    formState: { errors },
  } = useForm<FormData>({
    resolver: yupResolver(validationSchema),
    defaultValues: {
      test_id: selectedTestId || undefined,
      value: undefined,
      unit_id: undefined,
      population: 'adult_general',
    },
  });

  const watchedTestId = watch('test_id');

  // Update selected test when form test_id changes
  useEffect(() => {
    if (watchedTestId && watchedTestId !== selectedTestId) {
      setSelectedTestId(watchedTestId);
      // Reset unit selection when test changes
      setValue('unit_id', undefined as any);
    }
  }, [watchedTestId, selectedTestId, setValue]);

  // Update form when URL param changes
  useEffect(() => {
    if (testId) {
      const id = parseInt(testId, 10);
      if (!isNaN(id) && id !== selectedTestId) {
        setSelectedTestId(id);
        setValue('test_id', id);
      }
    }
  }, [testId, selectedTestId, setValue]);

  const handleBack = () => {
    navigate('/');
  };

  const onSubmit = (data: FormData) => {
    const request: EvaluationRequest = {
      test_id: data.test_id,
      value: data.value,
      unit_id: data.unit_id,
      population: data.population || 'adult_general',
    };

    // Reset previous evaluation error
    resetEvaluation();

    evaluate(request, {
      onSuccess: (result) => {
        setEvaluationResult(result);
        setActiveTab(0); // Switch to result tab
      },
    });
  };

  const isLoading = isLoadingTests || isLoadingTestDetail;

  return (
    <Container maxWidth="md">
      <Box sx={{ my: { xs: 3, sm: 4, md: 5 }, px: { xs: 2, sm: 0 } }}>
        {/* Back Button */}
        <Button
          startIcon={<ArrowBackIcon />}
          onClick={handleBack}
          sx={{ mb: 3 }}
          aria-label="Back to home page"
        >
          Back to Home
        </Button>

        {/* Header */}
        <Box sx={{ mb: 4 }}>
          <Typography 
            variant="h4" 
            component="h1" 
            gutterBottom
            sx={{ 
              fontSize: { xs: '1.75rem', sm: '2rem', md: '2.125rem' },
              fontWeight: 700,
              color: 'primary.main'
            }}
          >
            Lab Test Interpreter
          </Typography>
          <Typography 
            variant="body1" 
            color="text.secondary"
            sx={{ 
              fontSize: { xs: '0.95rem', sm: '1rem' },
              lineHeight: 1.6
            }}
          >
            Enter your test value to compare against educational reference ranges
          </Typography>
        </Box>

        {/* Main Form */}
        <Paper 
          elevation={3} 
          sx={{ 
            p: { xs: 3, sm: 4 },
            borderRadius: 2
          }}
          component="section"
          aria-label="Test evaluation form"
        >
          <form onSubmit={handleSubmit(onSubmit)}>
            <Box sx={{ display: 'flex', flexDirection: 'column', gap: { xs: 2.5, sm: 3 } }}>
              {/* All Tests Loading Error */}
              {allTestsError && (
                <Alert 
                  severity="error"
                  action={
                    <Button 
                      color="inherit" 
                      size="small" 
                      onClick={() => refetchAllTests()}
                      aria-label="Retry loading tests"
                    >
                      Retry
                    </Button>
                  }
                  role="alert"
                >
                  <Typography variant="body2" fontWeight="bold" gutterBottom>
                    Failed to Load Tests
                  </Typography>
                  <Typography variant="body2">
                    {allTestsError.message || 'Unable to load test list. Please try again.'}
                  </Typography>
                </Alert>
              )}

              {/* Test Selection Autocomplete */}
              <Controller
                name="test_id"
                control={control}
                render={({ field: { onChange, value } }) => (
                  <Autocomplete
                    options={allTests || []}
                    getOptionLabel={(option: TestSummary) =>
                      option.short_name
                        ? `${option.name} (${option.short_name})`
                        : option.name
                    }
                    value={
                      allTests?.find((test) => test.id === value) || null
                    }
                    onChange={(_, newValue) => {
                      onChange(newValue?.id || null);
                      // Reset evaluation result when test changes
                      setEvaluationResult(null);
                      resetEvaluation();
                    }}
                    loading={isLoadingTests}
                    disabled={!!allTestsError}
                    renderInput={(params) => (
                      <TextField
                        {...params}
                        label="Select Test"
                        placeholder="Search for a test..."
                        error={!!errors.test_id}
                        helperText={errors.test_id?.message}
                        inputProps={{
                          ...params.inputProps,
                          'aria-label': 'Select medical test',
                        }}
                        InputProps={{
                          ...params.InputProps,
                          endAdornment: (
                            <>
                              {isLoadingTests ? (
                                <CircularProgress color="inherit" size={20} />
                              ) : null}
                              {params.InputProps.endAdornment}
                            </>
                          ),
                        }}
                      />
                    )}
                    renderOption={(props, option) => (
                      <li {...props} key={option.id}>
                        <Box>
                          <Typography variant="body1">
                            {option.name}
                            {option.short_name && ` (${option.short_name})`}
                          </Typography>
                          {option.body_system && (
                            <Typography
                              variant="caption"
                              color="text.secondary"
                            >
                              {option.body_system}
                            </Typography>
                          )}
                        </Box>
                      </li>
                    )}
                  />
                )}
              />

              {/* Test Detail Error */}
              {testDetailError && (
                <Alert 
                  severity="error"
                  action={
                    <Button 
                      color="inherit" 
                      size="small" 
                      onClick={() => refetchTestDetail()}
                      aria-label="Retry loading test details"
                    >
                      Retry
                    </Button>
                  }
                  role="alert"
                >
                  <Typography variant="body2" fontWeight="bold" gutterBottom>
                    Failed to Load Test Details
                  </Typography>
                  <Typography variant="body2">
                    {testDetailError.message || 'Unable to load test details. Please try again.'}
                  </Typography>
                </Alert>
              )}

              {/* Test Detail Loading State */}
              {isLoadingTestDetail && selectedTestId && (
                <Box 
                  sx={{ 
                    display: 'flex', 
                    alignItems: 'center', 
                    gap: 2, 
                    p: 2, 
                    bgcolor: 'action.hover', 
                    borderRadius: 1 
                  }}
                  role="status"
                  aria-live="polite"
                  aria-label="Loading test details"
                >
                  <CircularProgress size={20} />
                  <Typography variant="body2" color="text.secondary">
                    Loading test details...
                  </Typography>
                </Box>
              )}

              {/* Test Description */}
              {testDetail && testDetail.description && (
                <Alert severity="info" sx={{ mt: -1 }}>
                  {testDetail.description}
                </Alert>
              )}

              {/* Value Input */}
              <Controller
                name="value"
                control={control}
                render={({ field }) => (
                  <TextField
                    {...field}
                    label="Test Value"
                    type="number"
                    placeholder="Enter your test value"
                    error={!!errors.value}
                    helperText={errors.value?.message}
                    inputProps={{
                      step: 'any',
                      min: 0,
                      'aria-label': 'Enter test value',
                    }}
                    onChange={(e) => {
                      const value = e.target.value;
                      field.onChange(value === '' ? undefined : parseFloat(value));
                    }}
                  />
                )}
              />

              {/* Unit Selection */}
              <Controller
                name="unit_id"
                control={control}
                render={({ field }) => (
                  <TextField
                    {...field}
                    select
                    label="Unit"
                    placeholder="Select unit"
                    error={!!errors.unit_id}
                    helperText={errors.unit_id?.message}
                    disabled={!testDetail || isLoadingTestDetail}
                    value={field.value || ''}
                    inputProps={{
                      'aria-label': 'Select measurement unit',
                    }}
                    onChange={(e) => {
                      const value = e.target.value;
                      field.onChange(value === '' ? undefined : parseInt(value, 10));
                    }}
                  >
                    {!testDetail || testDetail.valid_units.length === 0 ? (
                      <MenuItem value="" disabled>
                        {isLoadingTestDetail
                          ? 'Loading units...'
                          : 'Select a test first'}
                      </MenuItem>
                    ) : (
                      testDetail.valid_units.map((unit: UnitInfo) => (
                        <MenuItem key={unit.id} value={unit.id}>
                          {unit.name} ({unit.symbol})
                          {unit.is_base_unit && ' - Base Unit'}
                        </MenuItem>
                      ))
                    )}
                  </TextField>
                )}
              />

              {/* Evaluation Error */}
              {evaluationError && (
                <Alert 
                  severity="error"
                  onClose={() => resetEvaluation()}
                  role="alert"
                >
                  <Typography variant="body2" fontWeight="bold" gutterBottom>
                    Evaluation Failed
                  </Typography>
                  <Typography variant="body2">
                    {evaluationError.message || 'Unable to evaluate test value. Please check your inputs and try again.'}
                  </Typography>
                </Alert>
              )}

              {/* Submit Button */}
              <Button
                type="submit"
                variant="contained"
                size="large"
                disabled={isLoading || isEvaluating}
                aria-label="Check test value against reference range"
                sx={{ 
                  mt: 2,
                  py: 1.5,
                  fontSize: '1.125rem'
                }}
              >
                {isEvaluating ? (
                  <>
                    <CircularProgress size={20} sx={{ mr: 1 }} color="inherit" />
                    Evaluating...
                  </>
                ) : (
                  'Check Range (Educational)'
                )}
              </Button>

              {/* Educational Disclaimer */}
              <Alert 
                severity="warning" 
                sx={{ 
                  mt: 2,
                  '& .MuiAlert-message': {
                    width: '100%'
                  }
                }}
                role="note"
                aria-label="Educational disclaimer"
              >
                <Typography variant="body2" fontWeight="bold" gutterBottom>
                  Educational Information Only
                </Typography>
                <Typography variant="body2">
                  This tool provides educational information about typical
                  reference ranges. It is not a substitute for professional
                  medical advice, diagnosis, or treatment. Always consult with a
                  qualified healthcare provider about your test results.
                </Typography>
              </Alert>
            </Box>
          </form>
        </Paper>

        {/* Tabbed Interface for Results and Test Info */}
        {(evaluationResult || testDetail) && (
          <Box sx={{ mt: { xs: 3, sm: 4 } }}>
            <Paper 
              elevation={3}
              sx={{ borderRadius: 2 }}
            >
              <Tabs
                value={activeTab}
                onChange={(_, newValue) => setActiveTab(newValue)}
                aria-label="result and test info tabs"
                sx={{ 
                  borderBottom: 1, 
                  borderColor: 'divider',
                  px: { xs: 2, sm: 3 }
                }}
              >
                <Tab 
                  label="Result" 
                  disabled={!evaluationResult}
                  aria-label="View test result"
                  sx={{ 
                    fontSize: { xs: '0.875rem', sm: '1rem' },
                    minWidth: { xs: 80, sm: 120 }
                  }}
                />
                <Tab 
                  label="Test Info" 
                  disabled={!testDetail}
                  aria-label="View test information"
                  sx={{ 
                    fontSize: { xs: '0.875rem', sm: '1rem' },
                    minWidth: { xs: 80, sm: 120 }
                  }}
                />
              </Tabs>

              {/* Tab Panel for Result */}
              {activeTab === 0 && evaluationResult && (
                <Box 
                  role="tabpanel" 
                  aria-labelledby="result-tab"
                  sx={{ p: 0 }}
                >
                  <ResultDisplay result={evaluationResult} />
                </Box>
              )}

              {/* Tab Panel for Test Info */}
              {activeTab === 1 && testDetail && (
                <Box 
                  role="tabpanel" 
                  aria-labelledby="test-info-tab"
                  sx={{ p: 0 }}
                >
                  <TestInfoTab test={testDetail} />
                </Box>
              )}
            </Paper>
          </Box>
        )}
      </Box>
    </Container>
  );
};
