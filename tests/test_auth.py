from fastapi import status

async def test_register_success(client):
    payload = {"username": "newuser", "password": "newpassword123"}
    response = await client.post("/auth/register", json=payload)
    
    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    assert data["username"] == "newuser"
    assert "id" in data
    assert "password" not in data

async def test_register_duplicate_username(client, test_user):
    
    payload = {"username": "testuser", "password": "otherpassword"}
    response = await client.post("/auth/register", json=payload)
    
    assert response.status_code == status.HTTP_400_BAD_REQUEST
    assert response.json()["detail"] == "Username already registered"
    
async def test_login_success(client, test_user):
    login_data = {"username": "testuser", "password": "secret123"}
    response = await client.post("/auth/login", data=login_data)
    
    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    
    assert "access_token" in data
    assert "refresh_token" in data
    assert data["token_type"] == "bearer"
    

async def test_login_wrong_password(client, test_user):
    login_data = {"username": "testuser", "password": "WRONG_PASSWORD"}
    response = await client.post("/auth/login", data=login_data)
    
    assert response.status_code == status.HTTP_401_UNAUTHORIZED

async def test_login_nonexistent_user(client):
    login_data = {"username": "ghost", "password": "secret123"}
    response = await client.post("/auth/login", data=login_data)
    
    assert response.status_code == status.HTTP_401_UNAUTHORIZED
    
async def test_refresh_success(client, test_user):
    login_res = await client.post("/auth/login", data={"username": "testuser", "password": "secret123"})
    old_refresh = login_res.json()["refresh_token"]
    
    response = await client.post("/auth/refresh", json={"refresh_token": old_refresh})
    
    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    assert data["refresh_token"] != old_refresh

async def test_refresh_rotation_revoked_token(client, test_user):
    login_res = await client.post("/auth/login", data={"username": "testuser", "password": "secret123"})
    old_refresh = login_res.json()["refresh_token"]
    
    await client.post("/auth/refresh", json={"refresh_token": old_refresh})
    
    response = await client.post("/auth/refresh", json={"refresh_token": old_refresh})
    
    assert response.status_code == status.HTTP_401_UNAUTHORIZED
    assert response.json()["detail"] == "Invalid refresh token"
    
async def test_refresh_invalid_token(client):
    response = await client.post("/auth/refresh", json={"refresh_token": "fake_token_123"})
    assert response.status_code == status.HTTP_401_UNAUTHORIZED

async def test_refresh_with_access_token(client, test_user):
    login_res = await client.post("/auth/login", data={"username": "testuser", "password": "secret123"})
    access_token = login_res.json()["access_token"]
    
    response = await client.post("/auth/refresh", json={"refresh_token": access_token})
    
    assert response.status_code == status.HTTP_401_UNAUTHORIZED
    assert response.json()["detail"] == "Invalid refresh token"
