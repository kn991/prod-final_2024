import aiosqlite


async def create_tables():
    async with aiosqlite.connect('app/instance/travels.db') as db:
        await db.execute('''
            CREATE TABLE IF NOT EXISTS travels (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT UNIQUE NOT NULL,
                description TEXT,
                start_date DATE,
                end_date DATE,
                creator_id TEXT
            )
        ''')

        await db.execute('''
            CREATE TABLE IF NOT EXISTS travel_locations (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                travel_id INTEGER,
                location_name TEXT,
                visit_date DATE,
                FOREIGN KEY(travel_id) REFERENCES travels(id)
            )
        ''')

        await db.execute('''
            CREATE TABLE IF NOT EXISTS travel_members (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                travel_id INTEGER,
                user_id INTEGER,
                FOREIGN KEY(travel_id) REFERENCES travels(id),
                FOREIGN KEY(user_id) REFERENCES users(id)
            )
        ''')

        await db.commit()

