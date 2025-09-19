import aiosqlite


async def create_travel(name, description, start_date, end_date, creator_id):
    async with aiosqlite.connect('app/instance/travels.db') as db:
        cursor = await db.cursor()
        await cursor.execute('''
            INSERT INTO travels (name, description, start_date, end_date, creator_id)
            VALUES (?, ?, ?, ?, ?)
        ''', (name, description, start_date, end_date, creator_id))
        await db.commit()
        return cursor.lastrowid


async def edit_travel(travel_id, name=None, description=None, start_date=None, end_date=None):
    async with aiosqlite.connect('app/instance/travels.db') as db:
        query = 'UPDATE travels SET '
        args = []
        if name:
            query += 'name = ?, '
            args.append(name)
        if description:
            query += 'description = ?, '
            args.append(description)
        if start_date:
            query += 'start_date = ?, '
            args.append(start_date)
        if end_date:
            query += 'end_date = ?, '
            args.append(end_date)
        query = query.rstrip(', ') + ' WHERE id = ?'
        args.append(travel_id)

        await db.execute(query, tuple(args))
        await db.commit()


async def delete_travel(travel_id):
    async with aiosqlite.connect('app/instance/travels.db') as db:
        await db.execute('DELETE FROM travels WHERE id = ?', (travel_id,))
        await db.commit()


async def get_travels(user_id):
    async with aiosqlite.connect('app/instance/travels.db') as db:
        # Выбираем путешествия, созданные пользователем
        creator_cursor = await db.execute('''
            SELECT id, name, description, start_date, end_date
            FROM travels
            WHERE creator_id = ?
        ''', (user_id,))
        creator_rows = await creator_cursor.fetchall()

        # Выбираем путешествия, в которых пользователь является участником
        member_cursor = await db.execute('''
            SELECT t.id, t.name, t.description, t.start_date, t.end_date
            FROM travels t
            INNER JOIN travel_members tm ON t.id = tm.travel_id
            WHERE tm.user_id = ?
        ''', (user_id,))
        member_rows = await member_cursor.fetchall()

        # Объединяем результаты и удаляем дубликаты
        rows = list(set(creator_rows + member_rows))

        return rows


async def get_travel_details(travel_id, creator_id):
    async with aiosqlite.connect('app/instance/travels.db') as db:
        cursor = await db.execute('SELECT id FROM travels WHERE id = ? AND creator_id = ?', (travel_id, creator_id))
        travel = await cursor.fetchone()

        cursor = await db.execute('SELECT * FROM travel_locations WHERE travel_id = ?', (travel_id,))
        locations = await cursor.fetchall()

        cursor = await db.execute('SELECT user_id FROM travel_members WHERE travel_id = ?', (travel_id,))
        members = await cursor.fetchall()

        return travel, locations, members
