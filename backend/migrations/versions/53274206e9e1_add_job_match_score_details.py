
"""add job match score details

Revision ID: 53274206e9e1
Revises: 8c9dbca3d687
"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = "53274206e9e1"
down_revision: Union[str, Sequence[str], None] = "8c9dbca3d687"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column(
        "job_matches",
        sa.Column("required_experience", sa.Float(), nullable=True),
    )

    op.add_column(
        "job_matches",
        sa.Column("candidate_experience", sa.Float(), nullable=True),
    )

    op.add_column(
        "job_matches",
        sa.Column("experience_gap", sa.Float(), nullable=True),
    )

    op.add_column(
        "job_matches",
        sa.Column("score_breakdown", sa.JSON(), nullable=True),
    )


def downgrade() -> None:
    op.drop_column("job_matches", "score_breakdown")
    op.drop_column("job_matches", "experience_gap")
    op.drop_column("job_matches", "candidate_experience")
    op.drop_column("job_matches", "required_experience")
