from __future__ import annotations

import asyncpg


async def create_pool(dsn: str) -> asyncpg.Pool:
    return await asyncpg.create_pool(dsn)


async def ping(pool: asyncpg.Pool) -> bool:
    async with pool.acquire() as conn:
        value = await conn.fetchval("select 1")
    return value == 1
