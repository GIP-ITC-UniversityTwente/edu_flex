"""Add path_progress: the courses a saved path's owner has finished

D38 (frontend backlog item 25, progress tracking). One row per path with the
titles of the finished courses, in path order. A new table, like admin_user
and course_embedding, because the app's database user does not own `path`
(D18). Deleting a path deletes its row. The table starts empty.

Revision ID: c3d8f2a61b07
Revises: ab13eece22bd
Create Date: 2026-12-13 22:00:00.000000

"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision = 'c3d8f2a61b07'
down_revision = 'ab13eece22bd'
branch_labels = None
depends_on = None


def upgrade():
    op.create_table(
        'path_progress',
        sa.Column('path_id', sa.Integer(), nullable=False),
        sa.Column('completed_courses', postgresql.ARRAY(sa.String()), nullable=False),
        sa.Column('updated_at', sa.DateTime(), nullable=False),
        sa.ForeignKeyConstraint(['path_id'], ['path.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('path_id'),
    )


def downgrade():
    op.drop_table('path_progress')
