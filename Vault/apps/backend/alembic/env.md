# env.py

**Path:** `apps\backend\alembic\env.py`

## Imports
- `logging.config`
- `alembic`
- `sqlalchemy`
- `app.core.config`
- `app.core.database`
- `app.models`
- `asyncio`
- `sqlalchemy.ext.asyncio`

## Classes

## Functions
- `run_migrations_offline`
- `do_run_migrations`
- `run_migrations_online`

## Source Code
```python
from logging.config import fileConfig

from alembic import context
from sqlalchemy import pool

from app.core.config import get_settings
from app.core.database import Base
from app.models import knowledge  # noqa: F401

config = context.config
config.set_main_option("sqlalchemy.url", get_settings().effective_database_url)

if config.config_file_name is not None:
    fileConfig(config.config_file_name)

target_metadata = Base.metadata


def run_migrations_offline() -> None:
    url = config.get_main_option("sqlalchemy.url")
    context.configure(url=url, target_metadata=target_metadata, literal_binds=True)
    with context.begin_transaction():
        context.run_migrations()


import asyncio
from sqlalchemy.ext.asyncio import async_engine_from_config


def do_run_migrations(connection):
    context.configure(connection=connection, target_metadata=target_metadata)
    with context.begin_transaction():
        context.run_migrations()


async def run_async_migrations() -> None:
    connectable = async_engine_from_config(
        config.get_section(config.config_ini_section, {}),
        prefix="sqlalchemy.",
        poolclass=pool.NullPool,
    )
    async with connectable.connect() as connection:
        await connection.run_sync(do_run_migrations)
    await connectable.dispose()


def run_migrations_online() -> None:
    asyncio.run(run_async_migrations())


if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()

```
