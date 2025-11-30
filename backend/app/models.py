"""SQLAlchemy models for the Lab Test Interpreter."""
from sqlalchemy import (
    Column, Integer, String, Text, Boolean, DECIMAL, 
    ForeignKey, TIMESTAMP, CheckConstraint, UniqueConstraint, Index
)
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.database import Base


class Test(Base):
    """Medical test model."""
    __tablename__ = "tests"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(255), nullable=False)
    short_name = Column(String(50))
    description = Column(Text)
    body_system = Column(String(100))
    notes_general = Column(Text)
    is_popular = Column(Boolean, default=False)
    created_at = Column(TIMESTAMP, server_default=func.current_timestamp())
    updated_at = Column(TIMESTAMP, server_default=func.current_timestamp(), onupdate=func.current_timestamp())

    # Relationships
    test_units = relationship("TestUnit", back_populates="test", cascade="all, delete-orphan")
    reference_ranges = relationship("ReferenceRange", back_populates="test", cascade="all, delete-orphan")
    interpretation_texts = relationship("InterpretationText", back_populates="test", cascade="all, delete-orphan")
    aliases = relationship("TestAlias", back_populates="test", cascade="all, delete-orphan")

    # Index for search optimization
    __table_args__ = (
        Index('idx_test_name', 'name'),
    )


class Unit(Base):
    """Measurement unit model."""
    __tablename__ = "units"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False)
    symbol = Column(String(20), nullable=False)
    conversion_factor_to_base = Column(DECIMAL(20, 10), nullable=False)
    created_at = Column(TIMESTAMP, server_default=func.current_timestamp())

    # Relationships
    test_units = relationship("TestUnit", back_populates="unit", cascade="all, delete-orphan")
    reference_ranges = relationship("ReferenceRange", back_populates="unit", cascade="all, delete-orphan")


class TestUnit(Base):
    """Junction table linking tests to their valid units."""
    __tablename__ = "test_units"

    id = Column(Integer, primary_key=True, index=True)
    test_id = Column(Integer, ForeignKey("tests.id", ondelete="CASCADE"), nullable=False)
    unit_id = Column(Integer, ForeignKey("units.id", ondelete="CASCADE"), nullable=False)
    is_base_unit = Column(Boolean, default=False)

    # Relationships
    test = relationship("Test", back_populates="test_units")
    unit = relationship("Unit", back_populates="test_units")

    # Unique constraint to prevent duplicate test-unit pairs
    __table_args__ = (
        UniqueConstraint('test_id', 'unit_id', name='uq_test_unit'),
    )


class ReferenceRange(Base):
    """Reference range model for test values."""
    __tablename__ = "reference_ranges"

    id = Column(Integer, primary_key=True, index=True)
    test_id = Column(Integer, ForeignKey("tests.id", ondelete="CASCADE"), nullable=False)
    unit_id = Column(Integer, ForeignKey("units.id", ondelete="CASCADE"), nullable=False)
    min_value = Column(DECIMAL(20, 6))
    max_value = Column(DECIMAL(20, 6))
    population_tag = Column(String(100), nullable=False)
    source_reference = Column(Text)
    created_at = Column(TIMESTAMP, server_default=func.current_timestamp())
    updated_at = Column(TIMESTAMP, server_default=func.current_timestamp(), onupdate=func.current_timestamp())

    # Relationships
    test = relationship("Test", back_populates="reference_ranges")
    unit = relationship("Unit", back_populates="reference_ranges")


class InterpretationText(Base):
    """Interpretation text model for test results."""
    __tablename__ = "interpretation_texts"

    id = Column(Integer, primary_key=True, index=True)
    test_id = Column(Integer, ForeignKey("tests.id", ondelete="CASCADE"), nullable=False)
    category = Column(String(20), nullable=False)
    summary = Column(Text, nullable=False)
    detailed_text = Column(Text)
    severity_flag = Column(String(20))
    created_at = Column(TIMESTAMP, server_default=func.current_timestamp())
    updated_at = Column(TIMESTAMP, server_default=func.current_timestamp(), onupdate=func.current_timestamp())

    # Relationships
    test = relationship("Test", back_populates="interpretation_texts")

    # Check constraints
    __table_args__ = (
        CheckConstraint(
            "category IN ('low', 'normal', 'high')",
            name='ck_interpretation_category'
        ),
        CheckConstraint(
            "severity_flag IS NULL OR severity_flag IN ('info', 'warn', 'critical_seek_help')",
            name='ck_severity_flag'
        ),
    )


class TestAlias(Base):
    """Test alias model for search functionality."""
    __tablename__ = "test_aliases"

    id = Column(Integer, primary_key=True, index=True)
    test_id = Column(Integer, ForeignKey("tests.id", ondelete="CASCADE"), nullable=False)
    alias = Column(String(100), nullable=False, unique=True)

    # Relationships
    test = relationship("Test", back_populates="aliases")

    # Index for search optimization
    __table_args__ = (
        Index('idx_test_alias', 'alias'),
    )
