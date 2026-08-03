# 0001_initial.py

**Path:** `apps\backend\alembic\versions\0001_initial.py`

## Imports
- `alembic`
- `sqlalchemy`

## Classes

## Functions
- `upgrade`
- `downgrade`

## Source Code
```python
"""initial schema

Revision ID: 0001_initial
Revises:
Create Date: 2026-06-05
"""

from alembic import op
import sqlalchemy as sa

revision = "0001_initial"
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "manufacturers",
        sa.Column("id", sa.String(), primary_key=True),
        sa.Column("name", sa.String(length=255), nullable=False, unique=True),
        sa.Column("official_domain", sa.String(length=255), nullable=False),
        sa.Column("created_at", sa.DateTime(), server_default=sa.func.now(), nullable=False),
    )
    op.create_table(
        "products",
        sa.Column("id", sa.String(), primary_key=True),
        sa.Column(
            "manufacturer_id", sa.String(), sa.ForeignKey("manufacturers.id"), nullable=False
        ),
        sa.Column("name", sa.String(length=255), nullable=False),
        sa.Column("category", sa.String(length=255), nullable=False),
        sa.Column("vehicle_type", sa.String(length=255), nullable=False),
        sa.Column("powertrain", sa.String(length=255), nullable=False),
        sa.Column("created_at", sa.DateTime(), server_default=sa.func.now(), nullable=False),
    )
    op.create_table(
        "source_pages",
        sa.Column("id", sa.String(), primary_key=True),
        sa.Column("product_id", sa.String(), sa.ForeignKey("products.id"), nullable=True),
        sa.Column("source_url", sa.Text(), nullable=False),
        sa.Column("source_type", sa.String(length=32), nullable=False),
        sa.Column("title", sa.String(length=500), nullable=False),
        sa.Column("official", sa.Boolean(), nullable=False, default=True),
        sa.Column("raw_path", sa.Text(), nullable=True),
        sa.Column("accessed_at", sa.DateTime(), server_default=sa.func.now(), nullable=False),
    )
    op.create_table(
        "extracted_facts",
        sa.Column("id", sa.String(), primary_key=True),
        sa.Column("product_id", sa.String(), sa.ForeignKey("products.id"), nullable=True),
        sa.Column("field_name", sa.String(length=255), nullable=False),
        sa.Column("value", sa.Text(), nullable=False),
        sa.Column("source_url", sa.Text(), nullable=False),
        sa.Column("confidence", sa.Integer(), nullable=False),
        sa.Column("evidence_text", sa.Text(), nullable=False),
        sa.Column("verification_status", sa.String(length=64), nullable=False),
        sa.Column("created_at", sa.DateTime(), server_default=sa.func.now(), nullable=False),
    )
    for table in (
        "product_attributes",
        "comparisons",
        "query_history",
        "research_sessions",
        "trust_assessments",
    ):
        op.create_table(
            table,
            sa.Column("id", sa.String(), primary_key=True),
            sa.Column("created_at", sa.DateTime(), server_default=sa.func.now(), nullable=False),
        )


def downgrade() -> None:
    for table in (
        "trust_assessments",
        "research_sessions",
        "query_history",
        "comparisons",
        "product_attributes",
        "extracted_facts",
        "source_pages",
        "products",
        "manufacturers",
    ):
        op.drop_table(table)

```
