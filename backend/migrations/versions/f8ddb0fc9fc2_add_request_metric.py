"""Add request_metric: one row per path or skill request, for monitoring

D47. Written by src/monitoring.py when a request's root span ends: route,
outcome, path status and length, follow-up category, history kind, duration,
model calls, model time and tokens, and the trace id (joins path_feedback).
No learner text and no user id. A new table: the app's database user owns no
existing table (D18). Starts empty.

Revision ID: f8ddb0fc9fc2
Revises: f81a4c2d9e35
Create Date: 2026-12-14 11:00:00.000000

"""
from alembic import op
import sqlalchemy as sa

# revision identifiers, used by Alembic.
revision = 'f8ddb0fc9fc2'
down_revision = 'f81a4c2d9e35'
branch_labels = None
depends_on = None


def upgrade():
    op.create_table(
        'request_metric',
        sa.Column('id', sa.BigInteger(), nullable=False),
        sa.Column('created_at', sa.DateTime(), nullable=False),
        sa.Column('route', sa.String(length=40), nullable=False),
        sa.Column('outcome', sa.String(length=40), nullable=False),
        sa.Column('path_status', sa.String(length=40), nullable=True),
        sa.Column('path_length', sa.Integer(), nullable=True),
        sa.Column('follow_up_category', sa.String(length=20), nullable=True),
        sa.Column('history', sa.String(length=20), nullable=True),
        sa.Column('duration_ms', sa.Integer(), nullable=False),
        sa.Column('llm_calls', sa.Integer(), nullable=False),
        sa.Column('llm_failed_calls', sa.Integer(), nullable=False),
        sa.Column('llm_ms', sa.Integer(), nullable=False),
        sa.Column('prompt_tokens', sa.Integer(), nullable=False),
        sa.Column('completion_tokens', sa.Integer(), nullable=False),
        sa.Column('trace_id', sa.String(length=32), nullable=True),
        sa.PrimaryKeyConstraint('id'),
    )
    op.create_index('ix_request_metric_created_at', 'request_metric', ['created_at'])
    op.create_index('ix_request_metric_trace_id', 'request_metric', ['trace_id'])


def downgrade():
    op.drop_index('ix_request_metric_trace_id', table_name='request_metric')
    op.drop_index('ix_request_metric_created_at', table_name='request_metric')
    op.drop_table('request_metric')
