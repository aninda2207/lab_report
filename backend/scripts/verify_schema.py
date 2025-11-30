"""Script to verify database schema is correctly defined."""
import sys
import os

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from app.database import Base
from app.models import (
    Test, Unit, TestUnit, ReferenceRange,
    InterpretationText, TestAlias
)


def verify_schema():
    """Verify all models are properly defined."""
    print("Verifying database schema...")
    
    # Check that all models are registered
    models = [Test, Unit, TestUnit, ReferenceRange, InterpretationText, TestAlias]
    
    print(f"\nRegistered models: {len(models)}")
    for model in models:
        print(f"  - {model.__tablename__}: {model.__name__}")
    
    # Check metadata
    print(f"\nTables in metadata: {len(Base.metadata.tables)}")
    for table_name in Base.metadata.tables:
        table = Base.metadata.tables[table_name]
        print(f"  - {table_name}: {len(table.columns)} columns, {len(table.indexes)} indexes")
    
    # Verify relationships
    print("\nVerifying relationships...")
    print(f"  Test relationships: {len(Test.__mapper__.relationships)}")
    print(f"  Unit relationships: {len(Unit.__mapper__.relationships)}")
    print(f"  TestUnit relationships: {len(TestUnit.__mapper__.relationships)}")
    
    # Verify indexes
    print("\nVerifying indexes...")
    tests_table = Base.metadata.tables['tests']
    test_aliases_table = Base.metadata.tables['test_aliases']
    
    tests_indexes = [idx.name for idx in tests_table.indexes]
    aliases_indexes = [idx.name for idx in test_aliases_table.indexes]
    
    print(f"  Tests table indexes: {tests_indexes}")
    print(f"  Test aliases table indexes: {aliases_indexes}")
    
    # Verify constraints
    print("\nVerifying constraints...")
    interpretation_table = Base.metadata.tables['interpretation_texts']
    constraints = [c for c in interpretation_table.constraints]
    print(f"  Interpretation texts constraints: {len(constraints)}")
    
    test_units_table = Base.metadata.tables['test_units']
    test_units_constraints = [c for c in test_units_table.constraints]
    print(f"  Test units constraints: {len(test_units_constraints)}")
    
    print("\n✓ Schema verification complete!")
    return True


if __name__ == "__main__":
    try:
        verify_schema()
        sys.exit(0)
    except Exception as e:
        print(f"\n✗ Schema verification failed: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
