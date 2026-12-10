"""Add course_embedding table (pgvector) for course retrieval

Phase 2, D17. A separate table, not a column on `course`: the app's database
user can create tables but does not own `course`. Needs the `vector` extension,
which a superuser must create first (CREATE EXTENSION vector); this migration
does not create it.

Revision ID: 9c89ecc336ad
Revises: ee575a53dec3
Create Date: 2026-12-10 23:00:00.000000

"""
from alembic import op
import sqlalchemy as sa
from pgvector.sqlalchemy import Vector

# revision identifiers, used by Alembic.
revision = '9c89ecc336ad'
down_revision = 'ee575a53dec3'
branch_labels = None
depends_on = None


def upgrade():
    op.create_table(
        'course_embedding',
        sa.Column('course_id', sa.Integer(), nullable=False),
        sa.Column('model', sa.String(length=100), nullable=False),
        sa.Column('text_sha', sa.String(length=64), nullable=False),
        sa.Column('embedding', Vector(384), nullable=False),
        sa.Column('updated_at', sa.DateTime(), nullable=False),
        sa.ForeignKeyConstraint(['course_id'], ['course.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('course_id'),
    )


def downgrade():
    op.drop_table('course_embedding')
