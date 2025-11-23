import asyncio

import aiohttp
from pprint import pprint
from more_itertools import chunked
from models import DbSession, Person, close_orm, init_orm

URL = "https://www.swapi.tech/api/people/"
MAX_REQUESTS = 5


async def get_person(person_id, http_session):
    try:
        response = await http_session.get(f"{URL}{person_id}/")
        json_data = await response.json()
        return json_data
    except Exception:
        return None


async def insert_person(person_data: list[dict]):
    async with DbSession() as session:
        orm_people = [
            Person(
            birth_year=person["result"]["properties"]["birth_year"],
            eye_color=person["result"]["properties"]["eye_color"],
            gender=person["result"]["properties"]["gender"],
            hair_color=person["result"]["properties"]["hair_color"],
            homeworld=person["result"]["properties"]["homeworld"],
            mass=person["result"]["properties"]["mass"],
            name=person["result"]["properties"]["name"],
            skin_color=person["result"]["properties"]["skin_color"]
            ) for person in person_data if person["message"] == 'ok'
        ]
        session.add_all(orm_people)
        await session.commit()


async def main():
    await init_orm()
    async with aiohttp.ClientSession() as http_session:
        people_ids = range(1,101)
        all_tasks = []
        for people_ids_chunk in chunked(people_ids, MAX_REQUESTS):
            coros = [get_person(i, http_session) for i in people_ids_chunk]
            results = await asyncio.gather(*coros)
            task = asyncio.create_task(insert_person(results))
            all_tasks.append(task)
        await asyncio.gather(*all_tasks)
    await close_orm()


asyncio.run(main())



