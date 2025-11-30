"""Initial schema with all tables

Revision ID: 001_initial_schema
Revises: 
Create Date: 2024-01-01 00:00:00.000000

"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision = '001_initial_schema'
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    # Create tests table
    op.create_table(
        'tests',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('name', sa.String(length=255), nullable=False),
        sa.Column('short_name', sa.String(length=50), nullable=True),
        sa.Column('description', sa.Text(), nullable=True),
        sa.Column('body_system', sa.String(length=100), nullable=True),
        sa.Column('notes_general', sa.Text(), nullable=True),
        sa.Column('is_popular', sa.Boolean(), nullable=True, server_default='false'),
        sa.Column('created_at', sa.TIMESTAMP(), server_default=sa.text('CURRENT_TIMESTAMP'), nullable=True),
        sa.Column('updated_at', sa.TIMESTAMP(), server_default=sa.text('CURRENT_TIMESTAMP'), nullable=True),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index('idx_test_name', 'tests', ['name'], unique=False)
    op.create_index(op.f('ix_tests_id'), 'tests', ['id'], unique=False)

    # Create units table
    op.create_table(
        'units',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('name', sa.String(length=100), nullable=False),
        sa.Column('symbol', sa.String(length=20), nullable=False),
        sa.Column('conversion_factor_to_base', sa.DECIMAL(precision=20, scale=10), nullable=False),
        sa.Column('created_at', sa.TIMESTAMP(), server_default=sa.text('CURRENT_TIMESTAMP'), nullable=True),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_units_id'), 'units', ['id'], unique=False)

    # Create test_units junction table
    op.create_table(
        'test_units',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('test_id', sa.Integer(), nullable=False),
        sa.Column('unit_id', sa.Integer(), nullable=False),
        sa.Column('is_base_unit', sa.Boolean(), nullable=True, server_default='false'),
        sa.ForeignKeyConstraint(['test_id'], ['tests.id'], ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['unit_id'], ['units.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('test_id', 'unit_id', name='uq_test_unit')
    )
    op.create_index(op.f('ix_test_units_id'), 'test_units', ['id'], unique=False)

    # Create reference_ranges table
    op.create_table(
        'reference_ranges',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('test_id', sa.Integer(), nullable=False),
        sa.Column('unit_id', sa.Integer(), nullable=False),
        sa.Column('min_value', sa.DECIMAL(precision=20, scale=6), nullable=True),
        sa.Column('max_value', sa.DECIMAL(precision=20, scale=6), nullable=True),
        sa.Column('population_tag', sa.String(length=100), nullable=False),
        sa.Column('source_reference', sa.Text(), nullable=True),
        sa.Column('created_at', sa.TIMESTAMP(), server_default=sa.text('CURRENT_TIMESTAMP'), nullable=True),
        sa.Column('updated_at', sa.TIMESTAMP(), server_default=sa.text('CURRENT_TIMESTAMP'), nullable=True),
        sa.ForeignKeyConstraint(['test_id'], ['tests.id'], ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['unit_id'], ['units.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_reference_ranges_id'), 'reference_ranges', ['id'], unique=False)

    # Create interpretation_texts table
    op.create_table(
        'interpretation_texts',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('test_id', sa.Integer(), nullable=False),
        sa.Column('category', sa.String(length=20), nullable=False),
        sa.Column('summary', sa.Text(), nullable=False),
        sa.Column('detailed_text', sa.Text(), nullable=True),
        sa.Column('severity_flag', sa.String(length=20), nullable=True),
        sa.Column('created_at', sa.TIMESTAMP(), server_default=sa.text('CURRENT_TIMESTAMP'), nullable=True),
        sa.Column('updated_at', sa.TIMESTAMP(), server_default=sa.text('CURRENT_TIMESTAMP'), nullable=True),
        sa.CheckConstraint("category IN ('low', 'normal', 'high')", name='ck_interpretation_category'),
        sa.CheckConstraint(
            "severity_flag IS NULL OR severity_flag IN ('info', 'warn', 'critical_seek_help')",
            name='ck_severity_flag'
        ),
        sa.ForeignKeyConstraint(['test_id'], ['tests.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_interpretation_texts_id'), 'interpretation_texts', ['id'], unique=False)

    # Create test_aliases table
    op.create_table(
        'test_aliases',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('test_id', sa.Integer(), nullable=False),
        sa.Column('alias', sa.String(length=100), nullable=False),
        sa.ForeignKeyConstraint(['test_id'], ['tests.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('alias')
    )
    op.create_index('idx_test_alias', 'test_aliases', ['alias'], unique=False)
    op.create_index(op.f('ix_test_aliases_id'), 'test_aliases', ['id'], unique=False)


def downgrade() -> None:
    # Drop tables in reverse order
    op.drop_index(op.f('ix_test_aliases_id'), table_name='test_aliases')
    op.drop_index('idx_test_alias', table_name='test_aliases')
    op.drop_table('test_aliases')
    
    op.drop_index(op.f('ix_interpretation_texts_id'), table_name='interpretation_texts')
    op.drop_table('interpretation_texts')
    
    op.drop_index(op.f('ix_reference_ranges_id'), table_name='reference_ranges')
    op.drop_table('reference_ranges')
    
    op.drop_index(op.f('ix_test_units_id'), table_name='test_units')
    op.drop_table('test_units')
    
    op.drop_index(op.f('ix_units_id'), table_name='units')
    op.drop_table('units')
    
    op.drop_index(op.f('ix_tests_id'), table_name='tests')
    op.drop_index('idx_test_name', table_name='tests')
    op.drop_table('tests')
