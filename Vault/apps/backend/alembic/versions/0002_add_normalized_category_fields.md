# 0002_add_normalized_category_fields.py

**Path:** `apps\backend\alembic\versions\0002_add_normalized_category_fields.py`

## Imports
- `alembic`
- `sqlalchemy`

## Classes

## Functions
- `upgrade`
- `downgrade`

## Source Code
```python
"""Add normalized category fields

Revision ID: 0002
Revises: 0001
Create Date: 2026-06-22 15:40:00.000000

"""

from alembic import op
import sqlalchemy as sa

# revision identifiers, used by Alembic.
revision = "0002"
down_revision = "0001_initial"
branch_labels = None
depends_on = None


def upgrade():
    op.add_column(
        "products",
        sa.Column("original_category", sa.String(length=255), server_default="", nullable=False),
    )
    op.add_column(
        "products",
        sa.Column("normalized_category", sa.String(length=255), server_default="", nullable=False),
    )
    op.add_column(
        "products",
        sa.Column("parent_category", sa.String(length=255), server_default="", nullable=False),
    )
    op.add_column(
        "products",
        sa.Column("category_code", sa.String(length=255), server_default="", nullable=False),
    )


def downgrade():
    op.drop_column("products", "category_code")
    op.drop_column("products", "parent_category")
    op.drop_column("products", "normalized_category")
    op.drop_column("products", "original_category")

```
