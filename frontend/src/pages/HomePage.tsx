import { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import {
  Container,
  Box,
  Typography,
  TextField,
  Button,
  Grid,
  Card,
  CardContent,
  CardActionArea,
  CircularProgress,
  Alert,
} from '@mui/material';
import SearchIcon from '@mui/icons-material/Search';
import { useTests, useSearchTests } from '../api/hooks';
import type { TestSummary } from '../types/api';

export const HomePage = () => {
  const navigate = useNavigate();
  const [searchQuery, setSearchQuery] = useState('');
  const [isSearching, setIsSearching] = useState(false);

  // Fetch popular tests
  const {
    data: popularTests,
    isLoading: isLoadingPopular,
    error: popularError,
    refetch: refetchPopular,
  } = useTests(true);

  // Search tests (only enabled when actively searching)
  const {
    data: searchResults,
    isLoading: isLoadingSearch,
    error: searchError,
    refetch: refetchSearch,
  } = useSearchTests(searchQuery, isSearching);

  const handleSearchClick = () => {
    if (searchQuery.trim()) {
      setIsSearching(true);
    }
  };

  const handleSearchKeyPress = (event: React.KeyboardEvent<HTMLDivElement>) => {
    if (event.key === 'Enter' && searchQuery.trim()) {
      setIsSearching(true);
    }
  };

  const handleSearchChange = (event: React.ChangeEvent<HTMLInputElement>) => {
    setSearchQuery(event.target.value);
    // Reset search state when user clears the input
    if (!event.target.value.trim()) {
      setIsSearching(false);
    }
  };

  const handleTestSelect = (testId: number) => {
    navigate(`/test/${testId}`);
  };

  const renderTestCard = (test: TestSummary) => (
    <Grid item xs={12} sm={6} md={4} key={test.id}>
      <Card 
        sx={{ 
          height: '100%',
          display: 'flex',
          flexDirection: 'column'
        }}
      >
        <CardActionArea 
          onClick={() => handleTestSelect(test.id)}
          sx={{ 
            height: '100%',
            display: 'flex',
            flexDirection: 'column',
            alignItems: 'stretch',
            justifyContent: 'flex-start'
          }}
          aria-label={`View details for ${test.name} test`}
        >
          <CardContent sx={{ flexGrow: 1, p: 3 }}>
            <Typography 
              variant="h6" 
              component="div" 
              gutterBottom
              sx={{ 
                fontWeight: 600,
                color: 'text.primary',
                mb: 1
              }}
            >
              {test.name}
            </Typography>
            {test.short_name && (
              <Typography 
                variant="body2" 
                color="text.secondary" 
                gutterBottom
                sx={{ mb: 1.5 }}
              >
                ({test.short_name})
              </Typography>
            )}
            {test.body_system && (
              <Typography 
                variant="body2" 
                color="primary"
                sx={{ 
                  fontWeight: 500,
                  mt: 'auto'
                }}
              >
                {test.body_system}
              </Typography>
            )}
          </CardContent>
        </CardActionArea>
      </Card>
    </Grid>
  );

  // Determine which tests to display
  const displayTests = isSearching ? searchResults : popularTests;
  const isLoading = isSearching ? isLoadingSearch : isLoadingPopular;
  const error = isSearching ? searchError : popularError;
  const refetch = isSearching ? refetchSearch : refetchPopular;

  return (
    <Container maxWidth="lg">
      <Box sx={{ my: { xs: 3, sm: 4, md: 6 } }}>
        {/* Header */}
        <Box 
          sx={{ 
            textAlign: 'center', 
            mb: { xs: 4, sm: 5, md: 6 },
            px: { xs: 2, sm: 0 }
          }}
        >
          <Typography 
            variant="h3" 
            component="h1" 
            gutterBottom 
            sx={{ 
              fontSize: { xs: '2rem', sm: '2.5rem', md: '3rem' },
              fontWeight: 700,
              color: 'primary.main',
              mb: 2
            }}
          >
            Lab Test Interpreter
          </Typography>
          <Typography 
            variant="h6" 
            color="text.secondary" 
            sx={{ 
              fontSize: { xs: '1rem', sm: '1.125rem', md: '1.25rem' },
              maxWidth: '800px',
              mx: 'auto',
              lineHeight: 1.6
            }}
          >
            Educational information about medical laboratory test results
          </Typography>
        </Box>

        {/* Search Bar */}
        <Box 
          sx={{ 
            mb: { xs: 4, sm: 5 }, 
            display: 'flex', 
            flexDirection: { xs: 'column', sm: 'row' },
            gap: 2,
            px: { xs: 2, sm: 0 }
          }}
        >
          <TextField
            fullWidth
            variant="outlined"
            placeholder="Search for a test (e.g., Glucose, Hemoglobin, HbA1c)"
            value={searchQuery}
            onChange={handleSearchChange}
            onKeyPress={handleSearchKeyPress}
            inputProps={{
              'aria-label': 'Search for medical tests',
            }}
            InputProps={{
              startAdornment: <SearchIcon sx={{ mr: 1, color: 'action.active' }} />,
            }}
            sx={{
              '& .MuiOutlinedInput-root': {
                backgroundColor: 'background.paper',
              }
            }}
          />
          <Button
            variant="contained"
            onClick={handleSearchClick}
            disabled={!searchQuery.trim()}
            aria-label="Search tests"
            sx={{ 
              minWidth: { xs: '100%', sm: 140 },
              height: { xs: 48, sm: 56 }
            }}
          >
            Search
          </Button>
        </Box>

        {/* Section Title */}
        <Typography 
          variant="h5" 
          component="h2" 
          gutterBottom 
          sx={{ 
            mb: 3,
            px: { xs: 2, sm: 0 },
            fontSize: { xs: '1.25rem', sm: '1.5rem' },
            fontWeight: 600,
            color: 'text.primary'
          }}
        >
          {isSearching ? 'Search Results' : 'Popular Tests'}
        </Typography>

        {/* Loading State */}
        {isLoading && (
          <Box 
            sx={{ 
              display: 'flex', 
              flexDirection: 'column',
              alignItems: 'center',
              justifyContent: 'center', 
              my: 6,
              gap: 2
            }}
            role="status"
            aria-live="polite"
            aria-label="Loading tests"
          >
            <CircularProgress size={48} thickness={4} />
            <Typography variant="body2" color="text.secondary">
              Loading tests...
            </Typography>
          </Box>
        )}

        {/* Error State */}
        {error && (
          <Alert 
            severity="error" 
            sx={{ 
              mb: 3,
              mx: { xs: 2, sm: 0 }
            }}
            action={
              <Button 
                color="inherit" 
                size="small" 
                onClick={() => refetch()}
                aria-label="Retry loading tests"
              >
                Retry
              </Button>
            }
            role="alert"
          >
            <Typography variant="body2" fontWeight="bold" gutterBottom>
              {isSearching ? 'Search Failed' : 'Failed to Load Tests'}
            </Typography>
            <Typography variant="body2">
              {error.message || 'An error occurred while loading tests. Please try again.'}
            </Typography>
          </Alert>
        )}

        {/* Empty State */}
        {!isLoading && !error && displayTests && displayTests.length === 0 && (
          <Alert 
            severity="info"
            sx={{ mx: { xs: 2, sm: 0 } }}
            role="status"
          >
            {isSearching
              ? 'No tests found matching your search. Try a different term.'
              : 'No popular tests available.'}
          </Alert>
        )}

        {/* Test Cards Grid */}
        {!isLoading && !error && displayTests && displayTests.length > 0 && (
          <Grid 
            container 
            spacing={{ xs: 2, sm: 3 }}
            sx={{ px: { xs: 2, sm: 0 } }}
          >
            {displayTests.map(renderTestCard)}
          </Grid>
        )}
      </Box>
    </Container>
  );
};
