"""initial schema

Revision ID: 0001_initial
Revises: 
Create Date: 2026-03-11
"""
from alembic import op
import sqlalchemy as sa

revision = '0001_initial'
down_revision = None
branch_labels = None
depends_on = None

def upgrade():
    # Tables are managed by SQLAlchemy metadata for this deliverable.
    # Run `alembic stamp head` after initial create_all, or generate with autogenerate in a configured env.
    pass

def downgrade():
    pass
