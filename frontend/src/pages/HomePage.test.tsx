/**
 * Unit tests for HomePage component
 * Requirements: 1.1, 1.3, 1.4
 */
import { describe, it, expect, vi, beforeEach } from 'vitest';
import { render, screen, waitFor } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { BrowserRouter } from 'react-router-dom';
import { QueryClient, QueryClientProvider } from '@tanstack/react-query';
import { HomePage } from './HomePage';
import * as hooks from '../api/hooks';
import type { TestSummary } from '../types/api';

// Mock the API hooks
vi.mock('../api/hooks');

// Mock useNavigate
const mockNavigate = vi.fn();
vi.mock('react-router-dom', async () => {
  const actual = await vi.importActual('react-router-dom');
  return {
    ...actual,
    useNavigate: () => mockNavigate,
  };
});

describe('HomePage', () => {
  let queryClient: QueryClient;

  const mockPopularTests: TestSummary[] = [
    {
      id: 1,
      name: 'Glucose',
      short_name: 'GLU',
      body_system: 'Metabolic',
      is_popular: true,
    },
    {
      id: 2,
      name: 'Hemoglobin',
      short_name: 'Hb',
      body_system: 'Hematology',
      is_popular: true,
    },
  ];

  const mockSearchResults: TestSummary[] = [
    {
      id: 1,
      name: 'Glucose',
      short_name: 'GLU',
      body_system: 'Metabolic',
      is_popular: true,
    },
  ];

  beforeEach(() => {
    // Create a new QueryClient for each test
    queryClient = new QueryClient({
      defaultOptions: {
        queries: {
          retry: false,
        },
      },
    });

    // Reset mocks
    vi.clearAllMocks();
    mockNavigate.mockClear();
  });

  const renderHomePage = () => {
    return render(
      <QueryClientProvider client={queryClient}>
        <BrowserRouter>
          <HomePage />
        </BrowserRouter>
      </QueryClientProvider>
    );
  };

  describe('Search bar rendering', () => {
    it('should render search bar with placeholder text', () => {
      // Mock useTests to return popular tests
      vi.mocked(hooks.useTests).mockReturnValue({
        data: mockPopularTests,
        isLoading: false,
        error: null,
        refetch: vi.fn(),
      } as any);

      // Mock useSearchTests
      vi.mocked(hooks.useSearchTests).mockReturnValue({
        data: undefined,
        isLoading: false,
        error: null,
        refetch: vi.fn(),
      } as any);

      renderHomePage();

      const searchInput = screen.getByPlaceholderText(/search for a test/i);
      expect(searchInput).toBeInTheDocument();
    });

    it('should render search button', () => {
      vi.mocked(hooks.useTests).mockReturnValue({
        data: mockPopularTests,
        isLoading: false,
        error: null,
        refetch: vi.fn(),
      } as any);

      vi.mocked(hooks.useSearchTests).mockReturnValue({
        data: undefined,
        isLoading: false,
        error: null,
        refetch: vi.fn(),
      } as any);

      renderHomePage();

      const searchButton = screen.getByRole('button', { name: /search tests/i });
      expect(searchButton).toBeInTheDocument();
    });

    it('should have search button disabled when search query is empty', () => {
      vi.mocked(hooks.useTests).mockReturnValue({
        data: mockPopularTests,
        isLoading: false,
        error: null,
        refetch: vi.fn(),
      } as any);

      vi.mocked(hooks.useSearchTests).mockReturnValue({
        data: undefined,
        isLoading: false,
        error: null,
        refetch: vi.fn(),
      } as any);

      renderHomePage();

      const searchButton = screen.getByRole('button', { name: /search tests/i });
      expect(searchButton).toBeDisabled();
    });
  });

  describe('Popular tests display', () => {
    it('should display popular tests when loaded', async () => {
      vi.mocked(hooks.useTests).mockReturnValue({
        data: mockPopularTests,
        isLoading: false,
        error: null,
        refetch: vi.fn(),
      } as any);

      vi.mocked(hooks.useSearchTests).mockReturnValue({
        data: undefined,
        isLoading: false,
        error: null,
        refetch: vi.fn(),
      } as any);

      renderHomePage();

      // Check that popular tests are displayed
      expect(screen.getByText('Glucose')).toBeInTheDocument();
      expect(screen.getByText('Hemoglobin')).toBeInTheDocument();
      // Short names are wrapped in parentheses, so use a flexible matcher
      expect(screen.getByText(/GLU/)).toBeInTheDocument();
      expect(screen.getByText(/Hb/)).toBeInTheDocument();
    });

    it('should display "Popular Tests" heading', () => {
      vi.mocked(hooks.useTests).mockReturnValue({
        data: mockPopularTests,
        isLoading: false,
        error: null,
        refetch: vi.fn(),
      } as any);

      vi.mocked(hooks.useSearchTests).mockReturnValue({
        data: undefined,
        isLoading: false,
        error: null,
        refetch: vi.fn(),
      } as any);

      renderHomePage();

      expect(screen.getByText('Popular Tests')).toBeInTheDocument();
    });

    it('should display loading state while fetching popular tests', () => {
      vi.mocked(hooks.useTests).mockReturnValue({
        data: undefined,
        isLoading: true,
        error: null,
        refetch: vi.fn(),
      } as any);

      vi.mocked(hooks.useSearchTests).mockReturnValue({
        data: undefined,
        isLoading: false,
        error: null,
        refetch: vi.fn(),
      } as any);

      renderHomePage();

      expect(screen.getByRole('status', { name: /loading tests/i })).toBeInTheDocument();
      expect(screen.getByText(/loading tests\.\.\./i)).toBeInTheDocument();
    });

    it('should display error message when popular tests fail to load', () => {
      const mockError = new Error('Failed to fetch tests');
      
      vi.mocked(hooks.useTests).mockReturnValue({
        data: undefined,
        isLoading: false,
        error: mockError,
        refetch: vi.fn(),
      } as any);

      vi.mocked(hooks.useSearchTests).mockReturnValue({
        data: undefined,
        isLoading: false,
        error: null,
        refetch: vi.fn(),
      } as any);

      renderHomePage();

      expect(screen.getByRole('alert')).toBeInTheDocument();
      expect(screen.getByText(/failed to load tests/i)).toBeInTheDocument();
    });

    it('should display empty state when no popular tests available', () => {
      vi.mocked(hooks.useTests).mockReturnValue({
        data: [],
        isLoading: false,
        error: null,
        refetch: vi.fn(),
      } as any);

      vi.mocked(hooks.useSearchTests).mockReturnValue({
        data: undefined,
        isLoading: false,
        error: null,
        refetch: vi.fn(),
      } as any);

      renderHomePage();

      expect(screen.getByText(/no popular tests available/i)).toBeInTheDocument();
    });
  });

  describe('Navigation on test selection', () => {
    it('should navigate to test detail page when test card is clicked', async () => {
      const user = userEvent.setup();

      vi.mocked(hooks.useTests).mockReturnValue({
        data: mockPopularTests,
        isLoading: false,
        error: null,
        refetch: vi.fn(),
      } as any);

      vi.mocked(hooks.useSearchTests).mockReturnValue({
        data: undefined,
        isLoading: false,
        error: null,
        refetch: vi.fn(),
      } as any);

      renderHomePage();

      // Click on the Glucose test card
      const glucoseCard = screen.getByRole('button', { name: /view details for glucose test/i });
      await user.click(glucoseCard);

      // Verify navigation was called with correct test ID
      expect(mockNavigate).toHaveBeenCalledWith('/test/1');
    });

    it('should navigate to correct test when different test is selected', async () => {
      const user = userEvent.setup();

      vi.mocked(hooks.useTests).mockReturnValue({
        data: mockPopularTests,
        isLoading: false,
        error: null,
        refetch: vi.fn(),
      } as any);

      vi.mocked(hooks.useSearchTests).mockReturnValue({
        data: undefined,
        isLoading: false,
        error: null,
        refetch: vi.fn(),
      } as any);

      renderHomePage();

      // Click on the Hemoglobin test card
      const hemoglobinCard = screen.getByRole('button', { name: /view details for hemoglobin test/i });
      await user.click(hemoglobinCard);

      // Verify navigation was called with correct test ID
      expect(mockNavigate).toHaveBeenCalledWith('/test/2');
    });
  });

  describe('Search functionality', () => {
    it('should trigger search when search button is clicked', async () => {
      const user = userEvent.setup();
      const mockRefetch = vi.fn();

      vi.mocked(hooks.useTests).mockReturnValue({
        data: mockPopularTests,
        isLoading: false,
        error: null,
        refetch: vi.fn(),
      } as any);

      vi.mocked(hooks.useSearchTests).mockReturnValue({
        data: mockSearchResults,
        isLoading: false,
        error: null,
        refetch: mockRefetch,
      } as any);

      renderHomePage();

      // Type in search input
      const searchInput = screen.getByPlaceholderText(/search for a test/i);
      await user.type(searchInput, 'glucose');

      // Click search button
      const searchButton = screen.getByRole('button', { name: /search tests/i });
      await user.click(searchButton);

      // Verify search results are displayed
      await waitFor(() => {
        expect(screen.getByText('Search Results')).toBeInTheDocument();
      });
    });

    it('should trigger search when Enter key is pressed', async () => {
      const user = userEvent.setup();

      vi.mocked(hooks.useTests).mockReturnValue({
        data: mockPopularTests,
        isLoading: false,
        error: null,
        refetch: vi.fn(),
      } as any);

      vi.mocked(hooks.useSearchTests).mockReturnValue({
        data: mockSearchResults,
        isLoading: false,
        error: null,
        refetch: vi.fn(),
      } as any);

      renderHomePage();

      // Type in search input and press Enter
      const searchInput = screen.getByPlaceholderText(/search for a test/i);
      await user.type(searchInput, 'glucose{Enter}');

      // Verify search results heading is displayed
      await waitFor(() => {
        expect(screen.getByText('Search Results')).toBeInTheDocument();
      });
    });

    it('should display search results when search is performed', async () => {
      const user = userEvent.setup();

      vi.mocked(hooks.useTests).mockReturnValue({
        data: mockPopularTests,
        isLoading: false,
        error: null,
        refetch: vi.fn(),
      } as any);

      vi.mocked(hooks.useSearchTests).mockReturnValue({
        data: mockSearchResults,
        isLoading: false,
        error: null,
        refetch: vi.fn(),
      } as any);

      renderHomePage();

      // Perform search
      const searchInput = screen.getByPlaceholderText(/search for a test/i);
      await user.type(searchInput, 'glucose');
      
      const searchButton = screen.getByRole('button', { name: /search tests/i });
      await user.click(searchButton);

      // Verify search results are displayed
      await waitFor(() => {
        expect(screen.getByText('Search Results')).toBeInTheDocument();
        expect(screen.getByText('Glucose')).toBeInTheDocument();
      });
    });

    it('should not trigger search with empty query', async () => {
      vi.mocked(hooks.useTests).mockReturnValue({
        data: mockPopularTests,
        isLoading: false,
        error: null,
        refetch: vi.fn(),
      } as any);

      vi.mocked(hooks.useSearchTests).mockReturnValue({
        data: undefined,
        isLoading: false,
        error: null,
        refetch: vi.fn(),
      } as any);

      renderHomePage();

      // Try to click search button without entering text
      const searchButton = screen.getByRole('button', { name: /search tests/i });
      
      // Button should be disabled
      expect(searchButton).toBeDisabled();
      
      // Popular Tests heading should still be visible
      expect(screen.getByText('Popular Tests')).toBeInTheDocument();
    });

    it('should display empty search results message', async () => {
      const user = userEvent.setup();

      vi.mocked(hooks.useTests).mockReturnValue({
        data: mockPopularTests,
        isLoading: false,
        error: null,
        refetch: vi.fn(),
      } as any);

      vi.mocked(hooks.useSearchTests).mockReturnValue({
        data: [],
        isLoading: false,
        error: null,
        refetch: vi.fn(),
      } as any);

      renderHomePage();

      // Perform search
      const searchInput = screen.getByPlaceholderText(/search for a test/i);
      await user.type(searchInput, 'nonexistent');
      
      const searchButton = screen.getByRole('button', { name: /search tests/i });
      await user.click(searchButton);

      // Verify empty state message
      await waitFor(() => {
        expect(screen.getByText(/no tests found matching your search/i)).toBeInTheDocument();
      });
    });
  });

  describe('Body system display', () => {
    it('should display body system for tests that have it', () => {
      vi.mocked(hooks.useTests).mockReturnValue({
        data: mockPopularTests,
        isLoading: false,
        error: null,
        refetch: vi.fn(),
      } as any);

      vi.mocked(hooks.useSearchTests).mockReturnValue({
        data: undefined,
        isLoading: false,
        error: null,
        refetch: vi.fn(),
      } as any);

      renderHomePage();

      expect(screen.getByText('Metabolic')).toBeInTheDocument();
      expect(screen.getByText('Hematology')).toBeInTheDocument();
    });
  });
});
