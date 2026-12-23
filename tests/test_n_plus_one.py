import pytest
from sqlalchemy import event, delete
from sqlalchemy.ext.asyncio import async_sessionmaker, AsyncSession

from conftest import test_engine
from models import Product, Review


@pytest.fixture
def query_counter():
    counter = {"count": 0}

    def before_cursor_execute(conn, cursor, statement, parameters, context, executemany):
        counter["count"] += 1

    event.listen(test_engine.sync_engine, "before_cursor_execute", before_cursor_execute)
    yield counter
    event.remove(test_engine.sync_engine, "before_cursor_execute", before_cursor_execute)


async def _create_products_with_reviews(n: int):
    TestSession = async_sessionmaker(
        bind=test_engine,
        class_=AsyncSession,
        expire_on_commit=False,
    )

    async with TestSession() as session:
        await session.execute(delete(Review))
        await session.execute(delete(Product))
        await session.commit()

        products = []
        for i in range(n):
            p = Product(name=f"N1 Product {i}", price=100 + i, stock=1)
            session.add(p)
            products.append(p)

        await session.flush()

        for p in products:
            session.add_all([
                Review(text=f"review 1 for {p.name}", product_id=p.id),
                Review(text=f"review 2 for {p.name}", product_id=p.id),
            ])

        await session.commit()

        for p in products:
            await session.refresh(p)

        return products


async def test_bad_and_good_return_same_data(client):
    products = await _create_products_with_reviews(3)
    product_ids = {str(p.id) for p in products}

    bad = await client.get("/products/bad")
    good = await client.get("/products/good")

    assert bad.status_code == 200
    assert good.status_code == 200

    bad_map = {item["id"]: item for item in bad.json()}
    good_map = {item["id"]: item for item in good.json()}

    for pid in product_ids:
        assert pid in bad_map
        assert pid in good_map
        assert bad_map[pid] == good_map[pid]
        assert bad_map[pid]["reviews_count"] == 2


async def test_bad_does_n_plus_1_queries(client, query_counter):
    n = 3
    await _create_products_with_reviews(n)

    query_counter["count"] = 0
    response = await client.get("/products/bad")
    assert response.status_code == 200
    assert query_counter["count"] == 1 + n


async def test_good_does_2_queries(client, query_counter):
    await _create_products_with_reviews(3)

    query_counter["count"] = 0
    response = await client.get("/products/good")
    assert response.status_code == 200
    assert query_counter["count"] == 2