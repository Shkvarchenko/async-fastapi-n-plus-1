import json
from unittest.mock import AsyncMock, patch
from fastapi import status
import json
from main import app
from dependencies import get_current_user
from models import User


async def test_cache_hit_returns_cached_data(client):
    cached_items = [
        {
            "id": "11111111-1111-1111-1111-111111111111",
            "name": "Cached Laptop",
            "price": 999,
            "stock": 1,
        }
    ]
    with patch("routers.products.redis_client.get", new = AsyncMock(return_value = json.dumps(cached_items))):
        response = await client.get("/products/items")
        
    assert response.status_code == status.HTTP_200_OK
    assert response.json() == cached_items

async def test_cache_miss_writes_to_redis(client):
    with (
        patch("routers.products.redis_client.get", new=AsyncMock(return_value=None)),
        patch("routers.products.redis_client.set", new=AsyncMock()) as mock_set,
    ):
        response = await client.get("/products/items")

    assert response.status_code == status.HTTP_200_OK
    mock_set.assert_awaited_once()

    args, kwargs = mock_set.call_args
    assert args[0] == "products_list"
    assert kwargs["ex"] == 60
    json.loads(args[1])


        
async def test_create_item_invalidates_cache(client):
    app.dependency_overrides[get_current_user] = lambda: User(id=1, username="tester")

    with patch("routers.products.redis_client.delete", new=AsyncMock()) as mock_delete:
        response = await client.post(
            "/products/items",
            json={"name": "Cache Test Laptop", "price": 1000, "stock": 1},
        )

    assert response.status_code == status.HTTP_201_CREATED
    mock_delete.assert_awaited_once_with("products_list")