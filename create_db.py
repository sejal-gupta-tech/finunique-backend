import asyncio
import asyncpg

async def main():
    try:
        sys_conn = await asyncpg.connect(user='postgres', password='root', database='postgres', host='localhost')
        await sys_conn.execute('CREATE DATABASE "Finunique"')
        await sys_conn.close()
        print('Database Finunique created!')
    except asyncpg.exceptions.DuplicateDatabaseError:
        print('Database Finunique already exists!')

if __name__ == "__main__":
    asyncio.run(main())

