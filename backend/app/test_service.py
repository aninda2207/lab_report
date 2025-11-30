"""Test search and retrieval service."""
from typing import List, Optional
from sqlalchemy.orm import Session, joinedload
from sqlalchemy import or_, func
from app.models import Test, Unit, TestUnit, TestAlias, ReferenceRange


class TestService:
    """Service for searching and retrieving medical test information."""

    def __init__(self, db: Session):
        """Initialize the service with a database session.
        
        Args:
            db: SQLAlchemy database session
        """
        self.db = db

    def search_tests(self, query: str) -> List[Test]:
        """Search for tests by name or alias with case-insensitive substring matching.
        
        Searches across both test names and test aliases to find matching tests.
        
        Args:
            query: The search string to match against test names and aliases
            
        Returns:
            List of Test objects that match the search query
        """
        if not query or not query.strip():
            return []
        
        # Normalize query for case-insensitive search
        search_pattern = f"%{query.strip()}%"
        
        # Search in test names
        tests_by_name = (
            self.db.query(Test)
            .filter(func.lower(Test.name).like(func.lower(search_pattern)))
            .all()
        )
        
        # Search in test aliases
        tests_by_alias = (
            self.db.query(Test)
            .join(TestAlias)
            .filter(func.lower(TestAlias.alias).like(func.lower(search_pattern)))
            .all()
        )
        
        # Combine results and remove duplicates while preserving order
        seen_ids = set()
        results = []
        for test in tests_by_name + tests_by_alias:
            if test.id not in seen_ids:
                seen_ids.add(test.id)
                results.append(test)
        
        return results

    def get_test_by_id(self, test_id: int) -> Optional[Test]:
        """Retrieve a test by ID with related data (units, ranges).
        
        Eagerly loads related test_units, reference_ranges, and interpretation_texts
        to avoid N+1 query problems.
        
        Args:
            test_id: The ID of the test to retrieve
            
        Returns:
            Test object with related data if found, None otherwise
        """
        test = (
            self.db.query(Test)
            .options(
                joinedload(Test.test_units).joinedload(TestUnit.unit),
                joinedload(Test.reference_ranges).joinedload(ReferenceRange.unit),
                joinedload(Test.interpretation_texts),
                joinedload(Test.aliases)
            )
            .filter(Test.id == test_id)
            .first()
        )
        
        return test

    def get_valid_units(self, test_id: int) -> List[Unit]:
        """Get all valid units for a specific test.
        
        Args:
            test_id: The ID of the test
            
        Returns:
            List of Unit objects that are valid for this test
        """
        units = (
            self.db.query(Unit)
            .join(TestUnit)
            .filter(TestUnit.test_id == test_id)
            .all()
        )
        
        return units

    def get_popular_tests(self) -> List[Test]:
        """Get all tests marked as popular.
        
        Returns:
            List of Test objects where is_popular is True
        """
        tests = (
            self.db.query(Test)
            .filter(Test.is_popular == True)
            .all()
        )
        
        return tests
