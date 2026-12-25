import asyncpg
from config import DATABASE_URL

pool: asyncpg.Pool | None = None


async def init_db():
    global pool
    if not DATABASE_URL:
        return
    pool = await asyncpg.create_pool(DATABASE_URL)
    async with pool.acquire() as conn:
        await conn.execute("""
            CREATE TABLE IF NOT EXISTS ads (
                id SERIAL PRIMARY KEY,
                user_id BIGINT NOT NULL,
                username TEXT,
                photo_id TEXT NOT NULL,
                ad_type TEXT NOT NULL,
                price TEXT NOT NULL,
                binding TEXT NOT NULL,
                contact TEXT NOT NULL,
                extra_info TEXT NOT NULL,
                status TEXT DEFAULT 'pending',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            );
        """)


async def save_ad(data: dict, user_id: int, username: str | None) -> int:
    if not pool:
        return 0
    async with pool.acquire() as conn:
        row = await conn.fetchrow(
            """
            INSERT INTO ads (user_id, username, photo_id, ad_type, price, binding, contact, extra_info, status)
            VALUES ($1, $2, $3, $4, $5, $6, $7, $8, 'pending')
            RETURNING id
            """,
            user_id,
            username or "",
            data["photo_id"],
            data["ad_type"],
            data["price"],
            data["binding"],
            data["contact"],
            data["extra_info"],
        )
        return row["id"]


async def get_ad(ad_id: int) -> asyncpg.Record | None:
    if not pool:
        return None
    async with pool.acquire() as conn:
        return await conn.fetchrow("SELECT * FROM ads WHERE id = $1", ad_id)


async def update_ad_status(ad_id: int, status: str):
    if not pool:
        return
    async with pool.acquire() as conn:
        await conn.execute(
            "UPDATE ads SET status = $1 WHERE id = $2",
            status,
            ad_id,
        )


async def close_db():
    if pool:
        await pool.close()
