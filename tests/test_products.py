from main import app
from models import User
from dependencies import get_current_user
from fastapi import status
import uuid

async def test_get_all_items(client):
    response = await client.get("/products/items")
    assert response.status_code == status.HTTP_200_OK
    
async def test_get_invalid_uuid_format(client):
    response = await client.get("/products/items/not-a-uuid")
    
    assert response.status_code == status.HTTP_422_UNPROCESSABLE_CONTENT

async def test_get_some_items(client):
    app.dependency_overrides[get_current_user] = lambda: User(id=1, username="testuser")
    
    payload = {
        "name": "Excalibur", 
        "price": 999,
        "stock": 1
    }
    
    for i in range(3):
        payload["name"] = f"Excalibur {i}" 
        post_response = await client.post("/products/items", json=payload)
        assert post_response.status_code == status.HTTP_201_CREATED

    get_response = await client.get("/products/items")
    

    assert get_response.status_code == status.HTTP_200_OK
    data = get_response.json()
    
    assert len(data) == 3
    
    assert data[0]["name"] == "Excalibur 0"
    assert data[2]["name"] == "Excalibur 2"
     
async def test_get_404(client):
    random_id = str(uuid.uuid4())
    response =await client.get(f"/products/items/{random_id}")
    assert response.status_code == status.HTTP_404_NOT_FOUND    
    
    
async def test_post(client):
    app.dependency_overrides[get_current_user] = lambda: User(id=1, username= "testuser")
    payload = {
    "name": "Excalibur", 
    "price": 999,
    "stock": 1
    }
    response = await client.post("/products/items", json=payload)
    assert response.status_code == status.HTTP_201_CREATED
    data = response.json()
    assert data["name"] == "Excalibur"

async def test_post_401(client):
    payload = {
    "name": "Excalibur", 
    "price": 999,
    "stock": 1
    }
    response = await client.post("/products/items", json=payload)
    assert response.status_code == status.HTTP_401_UNAUTHORIZED
    
async def test_update_item_success(client):
    app.dependency_overrides[get_current_user] = lambda: User(id=1,username = "testuser")
    
    payload = {
        "name": "New Sword",
        "price": 100,
        "stock": 1
    }
    post_response = await client.post("/products/items", json=payload)
    item_id = post_response.json()["id"]
    update_payload = {
        "name": "Old Sword",
        "price": 1,
        "stock": 10
    }
    put_response = await client.put(f"/products/items/{item_id}", json=update_payload)
    assert put_response.status_code == status.HTTP_200_OK
    data = put_response.json()
    assert data["name"] == "Old Sword"
    assert data["price"] == 1
    assert data["stock"] == 10

async def test_put_item_404(client):
    app.dependency_overrides[get_current_user] = lambda: User(id=1, username="testuser")
    
    random_id = str(uuid.uuid4())
    payload = {"name": "Ghost", "price": 100, "stock": 1}
    
    response = await client.put(f"/products/items/{random_id}", json=payload)
    
    assert response.status_code == status.HTTP_404_NOT_FOUND

async def test_put_item_invalid_price(client):
    app.dependency_overrides[get_current_user] = lambda: User(id=1, username="testuser")
    
    post = await client.post("/products/items", json={"name": "Sword", "price": 100, "stock": 1})
    item_id = post.json()["id"]
    
    bad_payload = {"name": "Sword", "price": -50, "stock": 1}
    response = await client.put(f"/products/items/{item_id}", json=bad_payload)
    
    assert response.status_code == status.HTTP_422_UNPROCESSABLE_CONTENT

async def test_put_item_401(client):
    random_id = str(uuid.uuid4())
    payload = {"name": "Sword", "price": 100, "stock": 1}
    
    response = await client.put(f"/products/items/{random_id}", json=payload)
    
    assert response.status_code == status.HTTP_401_UNAUTHORIZED
    
    

async def test_patch_item_partial_update(client):
    app.dependency_overrides[get_current_user] = lambda: User(id=1,username="Testuser")
    payload = {
                "name": "New Sword",
                "price": 100,
                "stock": 1,
            }
    post_response = await client.post("/products/items", json=payload)
    assert post_response.status_code == status.HTTP_201_CREATED
    item_id = post_response.json()["id"]
    
    update_payload = {"name": "Old Sword"}
    
    patch_response = await client.patch(f"/products/items/{item_id}", json=update_payload)
    assert patch_response.status_code == status.HTTP_200_OK
    
    get_response = await client.get(f"/products/items/{item_id}")
    assert get_response.status_code == status.HTTP_200_OK
    data = get_response.json()
    assert data["name"] == "Old Sword"
    assert data["price"] == 100

async def test_patch_item_404(client):
    app.dependency_overrides[get_current_user] = lambda: User(id=1, username="testuser")
    random_id = str(uuid.uuid4())
    
    response = await client.patch(f"/products/items/{random_id}", json={"price": 999})
    assert response.status_code == status.HTTP_404_NOT_FOUND
    
async def test_patch_item_invalid_type(client):
    app.dependency_overrides[get_current_user] = lambda: User(id=1, username="testuser")
    
    post = await client.post("/products/items", json={"name": "Sword", "price": 100, "stock": 1})
    item_id = post.json()["id"]
    
    response = await client.patch(f"/products/items/{item_id}", json={"price": "бесплатно"})
    assert response.status_code == status.HTTP_422_UNPROCESSABLE_CONTENT

async def test_patch_item_401(client):
    random_id = str(uuid.uuid4())
    payload = {"price": 100}
    
    response = await client.patch(f"/products/items/{random_id}", json=payload)
    
    assert response.status_code == status.HTTP_401_UNAUTHORIZED
    
async def test_delete_item_success(client):
    app.dependency_overrides[get_current_user] = lambda: User(id=1, username="Testuser")
    payload = {
            "name": "New Sword",
            "price": 100,
            "stock": 1,
        }
    post_response = await client.post("/products/items", json=payload)
    assert post_response.status_code == status.HTTP_201_CREATED
    item_id = post_response.json()["id"]
    
    delete_response = await client.delete(f"/products/items/{item_id}")
    assert delete_response.status_code == status.HTTP_204_NO_CONTENT
    
    get_response = await client.get(f"/products/items/{item_id}")
    assert get_response.status_code == status.HTTP_404_NOT_FOUND
    
async def test_delete_item_404(client):
    app.dependency_overrides[get_current_user] = lambda: User(id=1, username="testuser")
    random_id = str(uuid.uuid4())
    
    response = await client.delete(f"/products/items/{random_id}")
    assert response.status_code == status.HTTP_404_NOT_FOUND
    
async def test_delete_item_twice(client):
    app.dependency_overrides[get_current_user] = lambda: User(id=1, username="testuser")

    post = await client.post("/products/items", json={"name": "Sword", "price": 100, "stock": 1})
    item_id = post.json()["id"]
    
    response1 = await client.delete(f"/products/items/{item_id}")
    assert response1.status_code == status.HTTP_204_NO_CONTENT
    
    response2 = await client.delete(f"/products/items/{item_id}")
    assert response2.status_code == status.HTTP_404_NOT_FOUND
    
async def test_delete_item_401(client):
    random_id = str(uuid.uuid4())
    
    response = await client.delete(f"/products/items/{random_id}")
    
    assert response.status_code == status.HTTP_401_UNAUTHORIZED

    
    