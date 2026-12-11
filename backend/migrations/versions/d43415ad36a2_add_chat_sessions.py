"""Add chat_sessions and chat_session_messages for per-user chat history

Phase 3 step 4, D30. A session groups one logged-in learner's /generate
turns; each turn is two messages (learner text, then the response as JSON
text). Anonymous requests are not stored. New tables, like course_embedding
and course_level: the legacy chat_messages table (265 rows, no user or
session) is left unchanged and no longer written. Deleting a user deletes
their sessions; deleting a session deletes its messages.

Revision ID: d43415ad36a2
Revises: 51c7a598c898
Create Date: 2026-12-11 19:00:00.000000

"""
from alembic import op
import sqlalchemy as sa

# revision identifiers, used by Alembic.
revision = 'd43415ad36a2'
down_revision = '51c7a598c898'
branch_labels = None
depends_on = None


def upgrade():
    op.create_table(
        'chat_sessions',
        sa.Column('id', sa.String(length=32), nullable=False),
        sa.Column('user_id', sa.String(length=32), nullable=False),
        sa.Column('title', sa.String(length=200), nullable=False),
        sa.Column('created_at', sa.DateTime(), nullable=False),
        sa.Column('updated_at', sa.DateTime(), nullable=False),
        sa.ForeignKeyConstraint(['user_id'], ['user.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id'),
    )
    op.create_index('ix_chat_sessions_user_id', 'chat_sessions', ['user_id'])
    op.create_table(
        'chat_session_messages',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('session_id', sa.String(length=32), nullable=False),
        sa.Column('role', sa.String(length=20), nullable=False),
        sa.Column('content', sa.Text(), nullable=False),
        sa.Column('created_at', sa.DateTime(), nullable=False),
        sa.CheckConstraint("role IN ('user', 'assistant')", name='chat_session_messages_role_check'),
        sa.ForeignKeyConstraint(['session_id'], ['chat_sessions.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id'),
    )
    op.create_index('ix_chat_session_messages_session_id', 'chat_session_messages', ['session_id'])


def downgrade():
    op.drop_index('ix_chat_session_messages_session_id', table_name='chat_session_messages')
    op.drop_table('chat_session_messages')
    op.drop_index('ix_chat_sessions_user_id', table_name='chat_sessions')
    op.drop_table('chat_sessions')
