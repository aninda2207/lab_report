"""Property-based tests for TestService search functionality.

Feature: lab-test-interpreter, Property 1: Search returns matching tests
Validates: Requirements 1.2, 1.5

Feature: lab-test-interpreter, Property 3: Valid units filtering
Validates: Requirements 2.2

This module uses property-based testing to verify that search functionality
correctly returns tests that match the search query by name or alias, and that
unit filtering correctly returns only valid units for a given test.
"""
import pytest
from contextlib import contextmanager
from hypothesis import given, strategies as st, settings, assume, HealthCheck
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app.database import Base
from app.models import Test, TestAlias, Unit, TestUnit
from app.test_service import TestService


@contextmanager
def get_test_db_session():
    """Context manager for creating a test database session."""
    engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(engine)
    SessionLocal = sessionmaker(bind=engine)
    session = SessionLocal()
    
    try:
        yield session
    finally:
        session.close()


# Hypothesis strategies for generating test data
@st.composite
def valid_test_name_strategy(draw):
    """Generate a valid test name using ASCII characters only."""
    # Use ASCII letters, numbers, and spaces for realistic medical test names
    name = draw(st.text(
        min_size=3, 
        max_size=50, 
        alphabet='ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789 -'
    ))
    # Ensure name is not just whitespace
    assume(name.strip())
    return name.strip()


@st.composite
def valid_test_strategy(draw):
    """Generate a valid Test object."""
    test_id = draw(st.integers(min_value=1, max_value=10000))
    name = draw(valid_test_name_strategy())
    short_name = draw(st.one_of(
        st.none(),
        st.text(min_size=2, max_size=10, alphabet='ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789')
    ))
    description = draw(st.text(min_size=10, max_size=200))
    body_system = draw(st.sampled_from(['Hematology', 'Chemistry', 'Endocrinology', 'Immunology', 'Renal']))
    is_popular = draw(st.booleans())
    
    return Test(
        id=test_id,
        name=name,
        short_name=short_name,
        description=description,
        body_system=body_system,
        is_popular=is_popular
    )


@st.composite
def valid_alias_strategy(draw):
    """Generate a valid test alias using ASCII characters only."""
    alias = draw(st.text(
        min_size=2, 
        max_size=20, 
        alphabet='ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789 -'
    ))
    # Ensure alias is not just whitespace
    assume(alias.strip())
    return alias.strip()


@st.composite
def matching_query_strategy(draw):
    """Generate a test and a query that should match it."""
    test = draw(valid_test_strategy())
    
    # Ensure test name is long enough to extract substrings
    assume(len(test.name) >= 3)
    
    # Choose a substring
    start = draw(st.integers(min_value=0, max_value=max(0, len(test.name) - 3)))
    end = draw(st.integers(min_value=start + 3, max_value=len(test.name)))
    substring = test.name[start:end]
    
    # Randomly change case
    query = draw(st.sampled_from([
        substring.lower(),
        substring.upper(),
        substring.title(),
        substring
    ]))
    
    return test, query


@st.composite
def alias_and_query_strategy(draw):
    """Generate a test with an alias and a query that matches the alias."""
    test = draw(valid_test_strategy())
    alias = draw(valid_alias_strategy())
    
    # Ensure alias is long enough to extract substrings
    assume(len(alias) >= 3)
    
    # Choose a substring from the alias
    start = draw(st.integers(min_value=0, max_value=max(0, len(alias) - 3)))
    end = draw(st.integers(min_value=start + 3, max_value=len(alias)))
    substring = alias[start:end]
    
    # Randomly change case
    query = draw(st.sampled_from([
        substring.lower(),
        substring.upper(),
        substring.title(),
        substring
    ]))
    
    return test, alias, query


class TestSearchMatchingProperty:
    """Property-based tests for search matching functionality."""
    
    @settings(max_examples=100, deadline=None, suppress_health_check=[HealthCheck.too_slow])
    @given(data=matching_query_strategy())
    def test_property_1_search_by_name_returns_matching_test(self, data):
        """Property 1: Search returns matching tests (by name)
        
        Feature: lab-test-interpreter, Property 1: Search returns matching tests
        Validates: Requirements 1.2, 1.5
        
        For any search query that is a substring of a test name (case-insensitive),
        the search should return that test.
        """
        test, query = data
        
        with get_test_db_session() as db_session:
            # Add test to database
            db_session.add(test)
            db_session.commit()
            
            # Perform search
            service = TestService(db_session)
            results = service.search_tests(query)
            
            # Verify the test is in the results
            result_ids = [t.id for t in results]
            assert test.id in result_ids, (
                f"Search for '{query}' should return test '{test.name}' "
                f"(case-insensitive substring match)"
            )
            
            # Verify all returned tests actually match the query
            for result in results:
                assert (
                    query.lower() in result.name.lower()
                ), f"Result '{result.name}' should contain query '{query}' (case-insensitive)"
    
    @settings(max_examples=100, deadline=None, suppress_health_check=[HealthCheck.too_slow])
    @given(data=alias_and_query_strategy())
    def test_property_1_search_by_alias_returns_matching_test(self, data):
        """Property 1: Search returns matching tests (by alias)
        
        Feature: lab-test-interpreter, Property 1: Search returns matching tests
        Validates: Requirements 1.2, 1.5
        
        For any search query that is a substring of a test alias (case-insensitive),
        the search should return that test.
        """
        test, alias, query = data
        
        with get_test_db_session() as db_session:
            # Add test to database
            db_session.add(test)
            db_session.commit()
            
            # Add alias for the test
            test_alias = TestAlias(test_id=test.id, alias=alias)
            db_session.add(test_alias)
            db_session.commit()
            
            # Perform search
            service = TestService(db_session)
            results = service.search_tests(query)
            
            # Verify the test is in the results
            result_ids = [t.id for t in results]
            assert test.id in result_ids, (
                f"Search for '{query}' should return test '{test.name}' "
                f"via alias '{alias}' (case-insensitive substring match)"
            )
    
    @settings(max_examples=100, deadline=None, suppress_health_check=[HealthCheck.too_slow])
    @given(
        test=valid_test_strategy(),
        non_matching_query=st.text(
            min_size=3,
            max_size=20,
            alphabet=st.characters(whitelist_categories=('Lu', 'Ll', 'Nd'))
        )
    )
    def test_property_1_search_non_matching_query_excludes_test(self, test, non_matching_query):
        """Property 1: Search returns only matching tests
        
        Feature: lab-test-interpreter, Property 1: Search returns matching tests
        Validates: Requirements 1.2, 1.5
        
        For any search query that does NOT match a test name or alias,
        the search should NOT return that test.
        """
        # Ensure the query doesn't match the test name
        assume(non_matching_query.lower() not in test.name.lower())
        assume(non_matching_query.strip())
        
        with get_test_db_session() as db_session:
            # Add test to database
            db_session.add(test)
            db_session.commit()
            
            # Perform search with non-matching query
            service = TestService(db_session)
            results = service.search_tests(non_matching_query)
            
            # Verify the test is NOT in the results
            result_ids = [t.id for t in results]
            assert test.id not in result_ids, (
                f"Search for '{non_matching_query}' should NOT return test '{test.name}' "
                f"(query does not match name)"
            )
    
    @settings(max_examples=100, deadline=None, suppress_health_check=[HealthCheck.too_slow])
    @given(
        tests=st.lists(valid_test_strategy(), min_size=2, max_size=5, unique_by=lambda t: t.id)
    )
    def test_property_1_search_returns_all_matching_tests(self, tests):
        """Property 1: Search returns all matching tests
        
        Feature: lab-test-interpreter, Property 1: Search returns matching tests
        Validates: Requirements 1.2, 1.5
        
        For any search query, all tests whose names contain the query should be returned.
        """
        # Pick a common substring that appears in at least one test name
        assume(len(tests) > 0)
        
        with get_test_db_session() as db_session:
            # Add all tests to database
            for test in tests:
                db_session.add(test)
            db_session.commit()
            
            # Use a substring from the first test's name as query
            first_test = tests[0]
            assume(len(first_test.name) >= 3)
            query = first_test.name[:3].lower()
            
            # Perform search
            service = TestService(db_session)
            results = service.search_tests(query)
            
            # Determine which tests should match
            expected_matches = [
                t for t in tests 
                if query.lower() in t.name.lower()
            ]
            
            # Verify all expected matches are in results
            result_ids = [t.id for t in results]
            for expected_test in expected_matches:
                assert expected_test.id in result_ids, (
                    f"Search for '{query}' should return test '{expected_test.name}'"
                )
            
            # Verify no unexpected tests are in results
            expected_ids = [t.id for t in expected_matches]
            for result in results:
                if result.id in [t.id for t in tests]:
                    assert result.id in expected_ids, (
                        f"Search for '{query}' should not return test '{result.name}' "
                        f"(does not match query)"
                    )
    
    @settings(max_examples=100, deadline=None, suppress_health_check=[HealthCheck.too_slow])
    @given(
        test=valid_test_strategy(),
        aliases=st.lists(valid_alias_strategy(), min_size=1, max_size=3, unique=True)
    )
    def test_property_1_search_no_duplicates_when_matching_multiple_aliases(self, test, aliases):
        """Property 1: Search returns each test only once
        
        Feature: lab-test-interpreter, Property 1: Search returns matching tests
        Validates: Requirements 1.2, 1.5
        
        For any test with multiple aliases, if a search query matches multiple aliases
        or both the name and an alias, the test should appear only once in results.
        """
        with get_test_db_session() as db_session:
            # Add test to database
            db_session.add(test)
            db_session.commit()
            
            # Add multiple aliases for the test
            for alias in aliases:
                test_alias = TestAlias(test_id=test.id, alias=alias)
                db_session.add(test_alias)
            db_session.commit()
            
            # Search with a query that might match multiple aliases
            # Use a common substring if possible
            query = aliases[0][:2] if len(aliases[0]) >= 2 else aliases[0]
            
            # Perform search
            service = TestService(db_session)
            results = service.search_tests(query)
            
            # Count how many times this test appears in results
            test_count = sum(1 for r in results if r.id == test.id)
            
            assert test_count <= 1, (
                f"Test '{test.name}' should appear at most once in search results, "
                f"but appeared {test_count} times"
            )
    
    @settings(max_examples=100, deadline=None)
    @given(query=st.just("") | st.just("   ") | st.just("\t") | st.just("\n"))
    def test_property_1_empty_or_whitespace_query_returns_empty(self, query):
        """Property 1: Empty or whitespace queries return no results
        
        Feature: lab-test-interpreter, Property 1: Search returns matching tests
        Validates: Requirements 1.2, 1.5
        
        For any empty or whitespace-only query, the search should return no results.
        """
        with get_test_db_session() as db_session:
            # Add a test to database
            test = Test(
                id=1,
                name="Glucose",
                description="Blood glucose test",
                is_popular=True
            )
            db_session.add(test)
            db_session.commit()
            
            # Perform search with empty/whitespace query
            service = TestService(db_session)
            results = service.search_tests(query)
            
            # Verify no results are returned
            assert len(results) == 0, (
                f"Empty or whitespace query '{repr(query)}' should return no results"
            )


class TestAliasSearchEquivalenceProperty:
    """Property-based tests for alias search equivalence functionality."""
    
    @settings(max_examples=100, deadline=None, suppress_health_check=[HealthCheck.too_slow])
    @given(
        test=valid_test_strategy(),
        aliases=st.lists(valid_alias_strategy(), min_size=2, max_size=5, unique=True)
    )
    def test_property_2_alias_search_equivalence(self, test, aliases):
        """Property 2: Test alias search equivalence
        
        Feature: lab-test-interpreter, Property 2: Test alias search equivalence
        Validates: Requirements 1.5
        
        For any test with multiple aliases, searching by any alias should return
        the same test. This ensures that all aliases are treated equivalently and
        lead to the same test result.
        """
        with get_test_db_session() as db_session:
            # Add test to database
            db_session.add(test)
            db_session.commit()
            
            # Add multiple aliases for the test
            for alias in aliases:
                test_alias = TestAlias(test_id=test.id, alias=alias)
                db_session.add(test_alias)
            db_session.commit()
            
            # Search by each alias and collect results
            service = TestService(db_session)
            results_by_alias = {}
            
            for alias in aliases:
                results = service.search_tests(alias)
                # Filter to only include our test (in case other tests match)
                matching_tests = [r for r in results if r.id == test.id]
                results_by_alias[alias] = matching_tests
            
            # Verify that searching by any alias returns the test
            for alias, results in results_by_alias.items():
                assert len(results) > 0, (
                    f"Searching by alias '{alias}' should return test '{test.name}'"
                )
                assert results[0].id == test.id, (
                    f"Searching by alias '{alias}' should return test with id {test.id}, "
                    f"but got test with id {results[0].id}"
                )
            
            # Verify that all aliases return the same test (equivalence)
            test_ids_found = [results[0].id for results in results_by_alias.values() if results]
            assert len(set(test_ids_found)) == 1, (
                f"All aliases should return the same test, but got different test IDs: "
                f"{test_ids_found}"
            )
            assert test_ids_found[0] == test.id, (
                f"All aliases should return test with id {test.id}, "
                f"but got test with id {test_ids_found[0]}"
            )
    
    @settings(max_examples=100, deadline=None, suppress_health_check=[HealthCheck.too_slow])
    @given(
        test=valid_test_strategy(),
        alias=valid_alias_strategy()
    )
    def test_property_2_alias_and_name_search_return_same_test(self, test, alias):
        """Property 2: Alias and name search return same test
        
        Feature: lab-test-interpreter, Property 2: Test alias search equivalence
        Validates: Requirements 1.5
        
        For any test with an alias, searching by the test name and searching by
        the alias should both return the same test, demonstrating equivalence
        between name-based and alias-based search.
        """
        with get_test_db_session() as db_session:
            # Add test to database
            db_session.add(test)
            db_session.commit()
            
            # Add alias for the test
            test_alias = TestAlias(test_id=test.id, alias=alias)
            db_session.add(test_alias)
            db_session.commit()
            
            # Search by test name
            service = TestService(db_session)
            results_by_name = service.search_tests(test.name)
            
            # Search by alias
            results_by_alias = service.search_tests(alias)
            
            # Filter to only our test
            name_matches = [r for r in results_by_name if r.id == test.id]
            alias_matches = [r for r in results_by_alias if r.id == test.id]
            
            # Verify both searches return the test
            assert len(name_matches) > 0, (
                f"Searching by name '{test.name}' should return the test"
            )
            assert len(alias_matches) > 0, (
                f"Searching by alias '{alias}' should return the test"
            )
            
            # Verify both return the same test (equivalence)
            assert name_matches[0].id == alias_matches[0].id, (
                f"Searching by name '{test.name}' and alias '{alias}' should return "
                f"the same test, but got different test IDs: {name_matches[0].id} vs {alias_matches[0].id}"
            )
            assert name_matches[0].id == test.id, (
                f"Both searches should return test with id {test.id}"
            )
    
    @settings(max_examples=100, deadline=None, suppress_health_check=[HealthCheck.too_slow])
    @given(
        test=valid_test_strategy(),
        aliases=st.lists(valid_alias_strategy(), min_size=2, max_size=4, unique=True)
    )
    def test_property_2_partial_alias_search_equivalence(self, test, aliases):
        """Property 2: Partial alias search equivalence
        
        Feature: lab-test-interpreter, Property 2: Test alias search equivalence
        Validates: Requirements 1.5
        
        For any test with multiple aliases, searching by a substring of any alias
        should return the same test, demonstrating that partial matching works
        equivalently across all aliases.
        """
        # Ensure aliases are long enough for substring matching
        assume(all(len(alias) >= 4 for alias in aliases))
        
        with get_test_db_session() as db_session:
            # Add test to database
            db_session.add(test)
            db_session.commit()
            
            # Add multiple aliases for the test
            for alias in aliases:
                test_alias = TestAlias(test_id=test.id, alias=alias)
                db_session.add(test_alias)
            db_session.commit()
            
            # Search by substring of each alias
            service = TestService(db_session)
            
            for alias in aliases:
                # Take first 3 characters as substring
                substring = alias[:3]
                results = service.search_tests(substring)
                
                # Check if our test is in the results
                matching_tests = [r for r in results if r.id == test.id]
                
                # If the substring matches this alias, the test should be returned
                if substring.lower() in alias.lower():
                    assert len(matching_tests) > 0, (
                        f"Searching by substring '{substring}' of alias '{alias}' "
                        f"should return test '{test.name}'"
                    )
                    assert matching_tests[0].id == test.id, (
                        f"Searching by substring '{substring}' should return test with id {test.id}"
                    )



@st.composite
def valid_unit_strategy(draw):
    """Generate a valid Unit object."""
    unit_id = draw(st.integers(min_value=1, max_value=10000))
    name = draw(st.text(
        min_size=3,
        max_size=50,
        alphabet='ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789 /-'
    ))
    assume(name.strip())
    
    symbol = draw(st.text(
        min_size=1,
        max_size=10,
        alphabet='ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789/%'
    ))
    assume(symbol.strip())
    
    # Generate realistic conversion factors (between 0.001 and 1000)
    conversion_factor = draw(st.floats(min_value=0.001, max_value=1000.0, allow_nan=False, allow_infinity=False))
    
    return Unit(
        id=unit_id,
        name=name.strip(),
        symbol=symbol.strip(),
        conversion_factor_to_base=conversion_factor
    )


class TestValidUnitsFilteringProperty:
    """Property-based tests for valid units filtering functionality."""
    
    @settings(max_examples=100, deadline=None, suppress_health_check=[HealthCheck.too_slow])
    @given(
        test=valid_test_strategy(),
        valid_units=st.lists(valid_unit_strategy(), min_size=1, max_size=5, unique_by=lambda u: u.id),
        invalid_units=st.lists(valid_unit_strategy(), min_size=1, max_size=3, unique_by=lambda u: u.id)
    )
    def test_property_3_valid_units_filtering(self, test, valid_units, invalid_units):
        """Property 3: Valid units filtering
        
        Feature: lab-test-interpreter, Property 3: Valid units filtering
        Validates: Requirements 2.2
        
        For any selected test, the unit dropdown should contain only units that are
        associated with that test in the test_units table. Units not associated with
        the test should not be returned.
        """
        # Ensure valid_units and invalid_units don't overlap
        valid_unit_ids = {u.id for u in valid_units}
        invalid_units = [u for u in invalid_units if u.id not in valid_unit_ids]
        assume(len(invalid_units) > 0)
        
        with get_test_db_session() as db_session:
            # Add test to database
            db_session.add(test)
            db_session.commit()
            
            # Add all units (both valid and invalid) to database
            for unit in valid_units + invalid_units:
                db_session.add(unit)
            db_session.commit()
            
            # Create test_unit associations ONLY for valid_units
            for unit in valid_units:
                test_unit = TestUnit(test_id=test.id, unit_id=unit.id)
                db_session.add(test_unit)
            db_session.commit()
            
            # Get valid units for the test
            service = TestService(db_session)
            returned_units = service.get_valid_units(test.id)
            
            # Verify all returned units are in the valid_units list
            returned_unit_ids = {u.id for u in returned_units}
            for returned_unit in returned_units:
                assert returned_unit.id in valid_unit_ids, (
                    f"Unit '{returned_unit.name}' (id={returned_unit.id}) was returned "
                    f"but is not associated with test '{test.name}' (id={test.id})"
                )
            
            # Verify all valid units are returned
            for valid_unit in valid_units:
                assert valid_unit.id in returned_unit_ids, (
                    f"Unit '{valid_unit.name}' (id={valid_unit.id}) is associated with "
                    f"test '{test.name}' (id={test.id}) but was not returned"
                )
            
            # Verify invalid units are NOT returned
            for invalid_unit in invalid_units:
                assert invalid_unit.id not in returned_unit_ids, (
                    f"Unit '{invalid_unit.name}' (id={invalid_unit.id}) is NOT associated "
                    f"with test '{test.name}' (id={test.id}) but was incorrectly returned"
                )
            
            # Verify the count matches
            assert len(returned_units) == len(valid_units), (
                f"Expected {len(valid_units)} units for test '{test.name}', "
                f"but got {len(returned_units)}"
            )
    
    @settings(max_examples=100, deadline=None, suppress_health_check=[HealthCheck.too_slow])
    @given(
        test=valid_test_strategy(),
        units=st.lists(valid_unit_strategy(), min_size=1, max_size=5, unique_by=lambda u: u.id)
    )
    def test_property_3_all_associated_units_returned(self, test, units):
        """Property 3: All associated units are returned
        
        Feature: lab-test-interpreter, Property 3: Valid units filtering
        Validates: Requirements 2.2
        
        For any test with associated units, get_valid_units should return all
        units that are associated with that test in the test_units table.
        """
        with get_test_db_session() as db_session:
            # Add test to database
            db_session.add(test)
            db_session.commit()
            
            # Add all units to database
            for unit in units:
                db_session.add(unit)
            db_session.commit()
            
            # Create test_unit associations for all units
            for unit in units:
                test_unit = TestUnit(test_id=test.id, unit_id=unit.id)
                db_session.add(test_unit)
            db_session.commit()
            
            # Get valid units for the test
            service = TestService(db_session)
            returned_units = service.get_valid_units(test.id)
            
            # Verify all associated units are returned
            returned_unit_ids = {u.id for u in returned_units}
            expected_unit_ids = {u.id for u in units}
            
            assert returned_unit_ids == expected_unit_ids, (
                f"Expected units {expected_unit_ids} for test '{test.name}', "
                f"but got {returned_unit_ids}"
            )
            
            # Verify the count matches
            assert len(returned_units) == len(units), (
                f"Expected {len(units)} units for test '{test.name}', "
                f"but got {len(returned_units)}"
            )
    
    @settings(max_examples=100, deadline=None, suppress_health_check=[HealthCheck.too_slow])
    @given(
        test=valid_test_strategy()
    )
    def test_property_3_no_units_returns_empty_list(self, test):
        """Property 3: Test with no associated units returns empty list
        
        Feature: lab-test-interpreter, Property 3: Valid units filtering
        Validates: Requirements 2.2
        
        For any test with no associated units in the test_units table,
        get_valid_units should return an empty list.
        """
        with get_test_db_session() as db_session:
            # Add test to database without any unit associations
            db_session.add(test)
            db_session.commit()
            
            # Get valid units for the test
            service = TestService(db_session)
            returned_units = service.get_valid_units(test.id)
            
            # Verify empty list is returned
            assert len(returned_units) == 0, (
                f"Expected empty list for test '{test.name}' with no associated units, "
                f"but got {len(returned_units)} units"
            )
            assert returned_units == [], (
                f"Expected empty list for test '{test.name}' with no associated units"
            )
    
    @settings(max_examples=100, deadline=None, suppress_health_check=[HealthCheck.too_slow])
    @given(
        tests=st.lists(valid_test_strategy(), min_size=2, max_size=3, unique_by=lambda t: t.id),
        units=st.lists(valid_unit_strategy(), min_size=3, max_size=6, unique_by=lambda u: u.id)
    )
    def test_property_3_units_filtered_by_test(self, tests, units):
        """Property 3: Units are correctly filtered by test
        
        Feature: lab-test-interpreter, Property 3: Valid units filtering
        Validates: Requirements 2.2
        
        For any set of tests with different unit associations, get_valid_units
        should return only the units associated with the specific test requested,
        not units from other tests.
        """
        assume(len(tests) >= 2)
        assume(len(units) >= len(tests))
        
        with get_test_db_session() as db_session:
            # Add all tests to database
            for test in tests:
                db_session.add(test)
            db_session.commit()
            
            # Add all units to database
            for unit in units:
                db_session.add(unit)
            db_session.commit()
            
            # Associate different units with different tests
            test_unit_mapping = {}
            for i, test in enumerate(tests):
                # Assign different units to each test
                start_idx = i
                end_idx = min(start_idx + 2, len(units))
                test_units = units[start_idx:end_idx]
                test_unit_mapping[test.id] = {u.id for u in test_units}
                
                for unit in test_units:
                    test_unit = TestUnit(test_id=test.id, unit_id=unit.id)
                    db_session.add(test_unit)
            db_session.commit()
            
            # Verify each test returns only its associated units
            service = TestService(db_session)
            for test in tests:
                returned_units = service.get_valid_units(test.id)
                returned_unit_ids = {u.id for u in returned_units}
                expected_unit_ids = test_unit_mapping[test.id]
                
                assert returned_unit_ids == expected_unit_ids, (
                    f"Test '{test.name}' (id={test.id}) should return units {expected_unit_ids}, "
                    f"but got {returned_unit_ids}"
                )
                
                # Verify no units from other tests are included
                for other_test in tests:
                    if other_test.id != test.id:
                        other_test_unit_ids = test_unit_mapping[other_test.id]
                        # Check if there are any units exclusive to the other test
                        exclusive_to_other = other_test_unit_ids - expected_unit_ids
                        for exclusive_unit_id in exclusive_to_other:
                            assert exclusive_unit_id not in returned_unit_ids, (
                                f"Test '{test.name}' (id={test.id}) should not return "
                                f"unit {exclusive_unit_id} which is exclusive to test "
                                f"'{other_test.name}' (id={other_test.id})"
                            )
    
    @settings(max_examples=100, deadline=None, suppress_health_check=[HealthCheck.too_slow])
    @given(
        test=valid_test_strategy(),
        unit=valid_unit_strategy()
    )
    def test_property_3_single_unit_association(self, test, unit):
        """Property 3: Single unit association works correctly
        
        Feature: lab-test-interpreter, Property 3: Valid units filtering
        Validates: Requirements 2.2
        
        For any test with a single associated unit, get_valid_units should
        return exactly that one unit.
        """
        with get_test_db_session() as db_session:
            # Add test and unit to database
            db_session.add(test)
            db_session.add(unit)
            db_session.commit()
            
            # Create test_unit association
            test_unit = TestUnit(test_id=test.id, unit_id=unit.id)
            db_session.add(test_unit)
            db_session.commit()
            
            # Get valid units for the test
            service = TestService(db_session)
            returned_units = service.get_valid_units(test.id)
            
            # Verify exactly one unit is returned
            assert len(returned_units) == 1, (
                f"Expected exactly 1 unit for test '{test.name}', "
                f"but got {len(returned_units)}"
            )
            
            # Verify it's the correct unit
            assert returned_units[0].id == unit.id, (
                f"Expected unit '{unit.name}' (id={unit.id}) for test '{test.name}', "
                f"but got unit with id={returned_units[0].id}"
            )
    
    @settings(max_examples=100, deadline=None, suppress_health_check=[HealthCheck.too_slow])
    @given(
        test=valid_test_strategy(),
        units=st.lists(valid_unit_strategy(), min_size=2, max_size=5, unique_by=lambda u: u.id)
    )
    def test_property_3_no_duplicate_units_returned(self, test, units):
        """Property 3: No duplicate units in results
        
        Feature: lab-test-interpreter, Property 3: Valid units filtering
        Validates: Requirements 2.2
        
        For any test with associated units, get_valid_units should return each
        unit exactly once, with no duplicates.
        """
        with get_test_db_session() as db_session:
            # Add test to database
            db_session.add(test)
            db_session.commit()
            
            # Add all units to database
            for unit in units:
                db_session.add(unit)
            db_session.commit()
            
            # Create test_unit associations
            for unit in units:
                test_unit = TestUnit(test_id=test.id, unit_id=unit.id)
                db_session.add(test_unit)
            db_session.commit()
            
            # Get valid units for the test
            service = TestService(db_session)
            returned_units = service.get_valid_units(test.id)
            
            # Verify no duplicates
            returned_unit_ids = [u.id for u in returned_units]
            unique_unit_ids = set(returned_unit_ids)
            
            assert len(returned_unit_ids) == len(unique_unit_ids), (
                f"Duplicate units found in results for test '{test.name}': "
                f"returned {len(returned_unit_ids)} units but only {len(unique_unit_ids)} unique"
            )
            
            # Verify each unit appears exactly once
            from collections import Counter
            unit_counts = Counter(returned_unit_ids)
            for unit_id, count in unit_counts.items():
                assert count == 1, (
                    f"Unit with id={unit_id} appears {count} times in results "
                    f"for test '{test.name}', should appear exactly once"
                )
