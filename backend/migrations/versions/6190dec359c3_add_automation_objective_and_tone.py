
"""add automation objective and tone

Revision ID: 6190dec359c3
Revises: 6717691daf2f
Create Date: 2026-12-16 09:32:48.583041

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = '6190dec359c3'
down_revision: Union[str, Sequence[str], None] = '6717691daf2f'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column(
        'automations',
        sa.Column(
            'objective',
            sa.Text(),
            nullable=False,
            server_default=sa.text("'Retomar contato com o cliente'"),
        ),
    )

    op.add_column(
        'automations',
        sa.Column(
            'tone',
            sa.String(length=30),
            nullable=False,
            server_default=sa.text("'AMIGAVEL'"),
        ),
    )


def downgrade() -> None:
    op.drop_column('automations', 'tone')
    op.drop_column('automations', 'objective')
