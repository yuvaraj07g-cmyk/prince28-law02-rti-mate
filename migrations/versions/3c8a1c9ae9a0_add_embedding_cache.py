"""add embedding_cache

Revision ID: 3c8a1c9ae9a0
Revises: 885c6d6e18a5
Create Date: 2026-12-01 14:31:22.493860

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql


# revision identifiers, used by Alembic.
revision: str = '3c8a1c9ae9a0'
down_revision: Union[str, Sequence[str], None] = '885c6d6e18a5'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    op.create_table(
        'embedding_cache',
        sa.Column('sha256', sa.String(length=64), nullable=False),
        sa.Column('model', sa.String(length=80), nullable=False),
        sa.Column('dims', sa.Integer(), nullable=False),
        sa.Column('vector', postgresql.ARRAY(sa.REAL()), nullable=False),
        sa.Column(
            'created_at',
            sa.DateTime(timezone=True),
            server_default=sa.text('now()'),
            nullable=False,
        ),
        sa.PrimaryKeyConstraint(
            'sha256',
            'model',
            'dims',
            name=op.f('pk_embedding_cache'),
        ),
    )


def downgrade() -> None:
    """Downgrade schema."""
    op.drop_table('embedding_cache')
