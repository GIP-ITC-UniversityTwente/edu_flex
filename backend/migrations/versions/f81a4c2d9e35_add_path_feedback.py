"""Add path_feedback: thumbs up or down on a generated path

D39 (frontend backlog item 26). One row per feedback, tied to the path's
generation by its OpenTelemetry trace id. Anyone may give feedback; the user
id is kept when logged in and set to NULL when the user is deleted. A new
table: the app's database user owns no existing table (D18). Starts empty.

Revision ID: f81a4c2d9e35
Revises: c3d8f2a61b07
Create Date: 2026-12-13 23:00:00.000000

"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision = 'f81a4c2d9e35'
down_revision = 'c3d8f2a61b07'
branch_labels = None
depends_on = None


def upgrade():
    op.create_table(
        'path_feedback',
        sa.Column('id', sa.String(length=32), nullable=False),
        sa.Column('trace_id', sa.String(length=32), nullable=True),
        sa.Column('rating', sa.SmallInteger(), nullable=False),
        sa.Column('reason', sa.Text(), nullable=True),
        sa.Column('target_title', sa.String(length=300), nullable=True),
        sa.Column('course_titles', postgresql.ARRAY(sa.String()), nullable=False),
        sa.Column('learner_text', sa.Text(), nullable=True),
        sa.Column('user_id', sa.String(length=32), nullable=True),
        sa.Column('created_at', sa.DateTime(), nullable=False),
        sa.Column('updated_at', sa.DateTime(), nullable=False),
        sa.CheckConstraint('rating IN (-1, 1)', name='path_feedback_rating_check'),
        sa.ForeignKeyConstraint(['user_id'], ['user.id'], ondelete='SET NULL'),
        sa.PrimaryKeyConstraint('id'),
    )
    op.create_index('ix_path_feedback_trace_id', 'path_feedback', ['trace_id'])


def downgrade():
    op.drop_index('ix_path_feedback_trace_id', table_name='path_feedback')
    op.drop_table('path_feedback')
