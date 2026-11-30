"""Persist opt-in browser quota subscriptions and their observed totals."""

import sqlalchemy as sa
from alembic import op

revision = "20261130_000000_quota_push"
down_revision = "20260918_000000_merge_scim_and_overflow_heads"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "quota_push_subscriptions",
        sa.Column("id", sa.String(64), primary_key=True),
        sa.Column("details", sa.LargeBinary(), nullable=False),
        sa.Column("primary", sa.Float(), nullable=True),
        sa.Column("weekly", sa.Float(), nullable=True),
    )


def downgrade() -> None:
    op.drop_table("quota_push_subscriptions")
