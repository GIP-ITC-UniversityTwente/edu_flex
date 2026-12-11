"""Add course_level table for difficulty-aware course selection

D21. One difficulty level per course (beginner / intermediate / advanced),
filled from the owner-reviewed eval labels by scripts/load_course_levels.py.
A separate table, like course_embedding: the app's database user can create
tables but does not own `course`. `text_sha` is the sha256 of the course
fields the level was judged from, so a later course edit shows as stale.

Revision ID: 51c7a598c898
Revises: 9c89ecc336ad
Create Date: 2026-12-11 10:00:00.000000

"""
from alembic import op
import sqlalchemy as sa

# revision identifiers, used by Alembic.
revision = '51c7a598c898'
down_revision = '9c89ecc336ad'
branch_labels = None
depends_on = None


def upgrade():
    op.create_table(
        'course_level',
        sa.Column('course_id', sa.Integer(), nullable=False),
        sa.Column('level', sa.String(length=20), nullable=False),
        sa.Column('source', sa.String(length=40), nullable=False),
        sa.Column('text_sha', sa.String(length=64), nullable=False),
        sa.Column('updated_at', sa.DateTime(), nullable=False),
        sa.CheckConstraint("level IN ('beginner', 'intermediate', 'advanced')",
                           name='course_level_level_check'),
        sa.ForeignKeyConstraint(['course_id'], ['course.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('course_id'),
    )


def downgrade():
    op.drop_table('course_level')
