"""
Initial Migration

Revision ID: 0001
Revises: 
Create Date: 2026-07-24 00:00:00.000000

"""

from alembic import op
import sqlalchemy as sa

# revision identifiers, used by Alembic.
revision = '0001'
down_revision = None
branch_labels = None
depends_on = None


def upgrade():
    """Create initial tables."""
    # Users table
    op.create_table(
        'users',
        sa.Column('id', sa.String(length=36), primary_key=True, index=True),
        sa.Column('email', sa.String(length=255), unique=True, index=True, nullable=False),
        sa.Column('hashed_password', sa.String(length=255), nullable=False),
        sa.Column('full_name', sa.String(length=255), nullable=False),
        sa.Column('is_active', sa.Boolean(), default=True),
        sa.Column('is_superuser', sa.Boolean(), default=False),
        sa.Column('email_verified', sa.Boolean(), default=False),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.func.now()),
        sa.Column('updated_at', sa.DateTime(timezone=True), server_default=sa.func.now(), onupdate=sa.func.now()),
    )
    
    # Agents table
    op.create_table(
        'agents',
        sa.Column('id', sa.String(length=36), primary_key=True, index=True),
        sa.Column('name', sa.String(length=100), nullable=False),
        sa.Column('description', sa.String(length=500), nullable=True),
        sa.Column('agent_type', sa.String(length=50), nullable=False),  # manager, submanager, specialist
        sa.Column('area', sa.String(length=50), nullable=True),  # backend, frontend, planejamento, etc.
        sa.Column('version', sa.String(length=20), default='1.0.0'),
        sa.Column('status', sa.String(length=20), default='active'),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.func.now()),
        sa.Column('updated_at', sa.DateTime(timezone=True), server_default=sa.func.now(), onupdate=sa.func.now()),
    )
    
    # Tasks table
    op.create_table(
        'tasks',
        sa.Column('id', sa.String(length=36), primary_key=True, index=True),
        sa.Column('title', sa.String(length=200), nullable=False),
        sa.Column('description', sa.String(length=2000), nullable=True),
        sa.Column('status', sa.String(length=20), default='pending'),  # pending, in_progress, completed, cancelled, failed
        sa.Column('priority', sa.String(length=20), default='medium'),  # low, medium, high, critical
        sa.Column('area', sa.String(length=50), nullable=False),  # frontend, backend, tests, devops, planejamento
        sa.Column('agent_id', sa.String(length=36), sa.ForeignKey('agents.id'), nullable=True),
        sa.Column('phase', sa.String(length=50), nullable=True),  # setup, architecture, implementation, etc.
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.func.now()),
        sa.Column('updated_at', sa.DateTime(timezone=True), server_default=sa.func.now(), onupdate=sa.func.now()),
        sa.Column('completed_at', sa.DateTime(timezone=True), nullable=True),
    )
    
    # Create indexes
    op.create_index(op.f('ix_users_email'), 'users', ['email'], unique=True)
    op.create_index(op.f('ix_agents_type'), 'agents', ['agent_type'])
    op.create_index(op.f('ix_agents_area'), 'agents', ['area'])
    op.create_index(op.f('ix_tasks_status'), 'tasks', ['status'])
    op.create_index(op.f('ix_tasks_area'), 'tasks', ['area'])
    op.create_index(op.f('ix_tasks_agent_id'), 'tasks', ['agent_id'])


def downgrade():
    """Drop all tables."""
    op.drop_table('tasks')
    op.drop_table('agents')
    op.drop_table('users')
