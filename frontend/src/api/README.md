# API Client Documentation

This directory contains the API client for the Lab Test Interpreter frontend application.

## Structure

- `types/api.ts` - TypeScript interfaces matching backend Pydantic models
- `api/client.ts` - Axios-based API client functions
- `api/hooks.ts` - React Query hooks for API calls
- `api/index.ts` - Exports for easy importing

## Configuration

The API base URL is configured via environment variable:

```env
VITE_API_URL=http://localhost:8000/api
```

If not set, it defaults to `http://localhost:8000/api`.

## Usage

### Using React Query Hooks (Recommended)

```typescript
import { useTests, useSearchTests, useTestById, useEvaluateTest } from './api';

// Fetch all tests
function TestList() {
  const { data: tests, isLoading, error } = useTests();
  // ...
}

// Fetch popular tests only
function PopularTests() {
  const { data: tests, isLoading, error } = useTests(true);
  // ...
}

// Search tests
function SearchTests() {
  const [query, setQuery] = useState('');
  const { data: results, isLoading } = useSearchTests(query, query.length > 0);
  // ...
}

// Get test details
function TestDetail({ testId }: { testId: number }) {
  const { data: test, isLoading } = useTestById(testId);
  // ...
}

// Evaluate test value
function EvaluateForm() {
  const { mutate, data, isLoading, error } = useEvaluateTest();
  
  const handleSubmit = (values) => {
    mutate({
      test_id: values.testId,
      value: values.value,
      unit_id: values.unitId,
      population: 'adult_general',
    });
  };
  // ...
}
```

### Using Client Functions Directly

```typescript
import { getTests, searchTests, getTestById, evaluateTest } from './api';

// Fetch all tests
const tests = await getTests();

// Fetch popular tests
const popularTests = await getTests(true);

// Search tests
const results = await searchTests('glucose');

// Get test details
const test = await getTestById(1);

// Evaluate test value
const result = await evaluateTest({
  test_id: 1,
  value: 95,
  unit_id: 1,
  population: 'adult_general',
});
```

## Error Handling

All API functions throw errors that can be caught:

```typescript
try {
  const tests = await getTests();
} catch (error) {
  console.error('Failed to fetch tests:', error.message);
}
```

With React Query hooks, errors are available in the `error` property:

```typescript
const { data, error, isError } = useTests();

if (isError) {
  return <div>Error: {error.message}</div>;
}
```

## Types

All TypeScript types are exported from `types/api.ts`:

```typescript
import type {
  TestSummary,
  TestDetail,
  UnitInfo,
  EvaluationRequest,
  EvaluationResult,
  ReferenceRangeInfo,
  InterpretationInfo,
} from './types';
```

## Testing

The API client includes comprehensive unit tests. Run tests with:

```bash
npm test
```

For testing purposes, you can inject a mock axios instance:

```typescript
import { setApiClient } from './api/client';

// In tests
setApiClient(mockAxiosInstance);
```
