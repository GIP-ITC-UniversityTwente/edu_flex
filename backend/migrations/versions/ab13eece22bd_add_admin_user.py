"""Add admin_user: users who may change the course catalogue

F25 (security review 2026-12-13): any logged-in user could edit or delete any
course, profile or path. A row in admin_user grants the admin role; only
admins change courses, owners or admins change profiles and paths. A new
table, like course_embedding and course_level, because the app's database user
does not own `user` (D18). Deleting a user removes the grant. The table starts
empty: grant with `python -m scripts.set_admin grant <email>`.

Revision ID: ab13eece22bd
Revises: d43415ad36a2
Create Date: 2026-12-13 10:30:00.000000

"""
from alembic import op
import sqlalchemy as sa

# revision identifiers, used by Alembic.
revision = 'ab13eece22bd'
down_revision = 'd43415ad36a2'
branch_labels = None
depends_on = None


def upgrade():
    op.create_table(
        'admin_user',
        sa.Column('user_id', sa.String(length=32), nullable=False),
        sa.Column('granted_at', sa.DateTime(), nullable=False),
        sa.ForeignKeyConstraint(['user_id'], ['user.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('user_id'),
    )


def downgrade():
    op.drop_table('admin_user')
