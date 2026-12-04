
"""add recommendation history and saved jobs

Revision ID: c04882ab3f30
Revises: 4794708d6c02
Create Date: 2026-12-04 09:29:52.831214

"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = 'c04882ab3f30'
down_revision: Union[str, Sequence[str], None] = '4794708d6c02'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""

    # Create saved jobs table
    op.create_table(
        'saved_jobs',

        sa.Column('id', sa.UUID(), nullable=False),
        sa.Column('user_id', sa.UUID(), nullable=False),
        sa.Column('job_id', sa.UUID(), nullable=False),

        sa.Column(
            'saved_at',
            sa.DateTime(timezone=True),
            server_default=sa.text('now()'),
            nullable=True
        ),

        sa.ForeignKeyConstraint(['job_id'], ['jobs.id']),
        sa.ForeignKeyConstraint(['user_id'], ['users.id']),

        sa.PrimaryKeyConstraint('id'),

        sa.UniqueConstraint(
            'user_id',
            'job_id',
            name='uq_saved_jobs_user_job'
        )
    )

    # Add resume tracking to recommendations
    op.add_column(
        'job_recommendations',
        sa.Column('resume_id', sa.UUID(), nullable=False)
    )

    # Add recommendation batch tracking
    op.add_column(
        'job_recommendations',
        sa.Column('batch_id', sa.UUID(), nullable=False)
    )

    # Add batch index
    op.create_index(
        'ix_job_recommendations_batch_id',
        'job_recommendations',
        ['batch_id'],
        unique=False
    )

    # Add explicitly named foreign key
    op.create_foreign_key(
        'fk_job_recommendations_resume_id_resumes',
        'job_recommendations',
        'resumes',
        ['resume_id'],
        ['id']
    )


def downgrade() -> None:
    """Downgrade schema."""

    op.drop_constraint(
        'fk_job_recommendations_resume_id_resumes',
        'job_recommendations',
        type_='foreignkey'
    )

    op.drop_index(
        'ix_job_recommendations_batch_id',
        table_name='job_recommendations'
    )

    op.drop_column('job_recommendations', 'batch_id')
    op.drop_column('job_recommendations', 'resume_id')

    op.drop_table('saved_jobs')
