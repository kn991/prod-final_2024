import aiosqlite


async def add_member(travel_id, user_id):
    async with aiosqlite.connect('app/instance/travels.db') as db:
        cursor = await db.cursor()
        await cursor.execute('''
            INSERT INTO travel_members (travel_id, user_id)
            VALUES (?, ?)
        ''', (travel_id, user_id))
        await db.commit()


async def remove_member(travel_id, user_id):
    async with aiosqlite.connect('app/instance/travels.db') as db:
        await db.execute('DELETE FROM travel_members WHERE travel_id = ? AND user_id = ?', (travel_id, user_id))
        await db.commit()


async def get_travel_members(travel_id):
    async with aiosqlite.connect('app/instance/travels.db') as db:
        cursor = await db.execute('SELECT user_id FROM travel_members WHERE travel_id = ?', (travel_id,))
        rows = await cursor.fetchall()
        return rows


async def is_user_exists(user_id):
    async with aiosqlite.connect('app/instance/travels.db') as db:
        cursor = await db.execute('SELECT id FROM users WHERE user_id = ?', (user_id,))
        res = await cursor.fetchone()
        return res
