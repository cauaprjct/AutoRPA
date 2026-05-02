"""create whatsapp tables

Revision ID: 004
Revises: 003
Create Date: 2026-05-02 16:00:00.000000

"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision = '004'
down_revision = '003'
branch_labels = None
depends_on = None


def upgrade() -> None:
    # Create whatsapp_users table
    op.create_table(
        'whatsapp_users',
        sa.Column('id', postgresql.UUID(as_uuid=True), server_default=sa.text('gen_random_uuid()'), nullable=False),
        sa.Column('user_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('tenant_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('phone_number', sa.String(length=20), nullable=False),
        sa.Column('is_verified', sa.Boolean(), nullable=False, server_default='false'),
        sa.Column('notifications_enabled', sa.Boolean(), nullable=False, server_default='true'),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
        sa.ForeignKeyConstraint(['tenant_id'], ['tenants.id'], ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['user_id'], ['users.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('user_id'),
        sa.UniqueConstraint('phone_number')
    )
    op.create_index(op.f('ix_whatsapp_users_phone_number'), 'whatsapp_users', ['phone_number'], unique=True)
    op.create_index(op.f('ix_whatsapp_users_tenant_id'), 'whatsapp_users', ['tenant_id'], unique=False)
    op.create_index(op.f('ix_whatsapp_users_user_id'), 'whatsapp_users', ['user_id'], unique=True)

    # Create whatsapp_verification_codes table
    op.create_table(
        'whatsapp_verification_codes',
        sa.Column('id', postgresql.UUID(as_uuid=True), server_default=sa.text('gen_random_uuid()'), nullable=False),
        sa.Column('user_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('code', sa.String(length=6), nullable=False),
        sa.Column('phone_number', sa.String(length=20), nullable=False),
        sa.Column('expires_at', sa.DateTime(timezone=True), nullable=False),
        sa.Column('attempts', sa.Integer(), nullable=False, server_default='0'),
        sa.Column('is_used', sa.Boolean(), nullable=False, server_default='false'),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
        sa.ForeignKeyConstraint(['user_id'], ['users.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_whatsapp_verification_codes_user_id'), 'whatsapp_verification_codes', ['user_id'], unique=False)


def downgrade() -> None:
    op.drop_index(op.f('ix_whatsapp_verification_codes_user_id'), table_name='whatsapp_verification_codes')
    op.drop_table('whatsapp_verification_codes')
    op.drop_index(op.f('ix_whatsapp_users_user_id'), table_name='whatsapp_users')
    op.drop_index(op.f('ix_whatsapp_users_tenant_id'), table_name='whatsapp_users')
    op.drop_index(op.f('ix_whatsapp_users_phone_number'), table_name='whatsapp_users')
    op.drop_table('whatsapp_users')
