import aiosqlite


async def add_location(travel_id, location_name, visit_date):
    async with aiosqlite.connect('app/instance/travels.db') as db:
        await db.execute('''
            INSERT INTO travel_locations (travel_id, location_name, visit_date)
            VALUES (?, ?, ?)
        ''', (travel_id, location_name, visit_date))
        await db.commit()


async def remove_location(location_id):
    async with aiosqlite.connect('app/instance/travels.db') as db:
        await db.execute('DELETE FROM travel_locations WHERE id = ?', (location_id,))
        await db.commit()


async def get_travel_locations(travel_id):
    async with aiosqlite.connect('app/instance/travels.db') as db:
        cursor = await db.execute('SELECT id, location_name, visit_date FROM travel_locations WHERE travel_id = ?', (travel_id,))
        rows = await cursor.fetchall()
        return rows


async def get_location_date(location_name):
    async with aiosqlite.connect('app/instance/travels.db') as db:
        cursor = await db.execute(
            'SELECT visit_date FROM travel_locations WHERE location_name = ?', (location_name,)
        )
        res = await cursor.fetchone()
        return res
