from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload
from uuid import UUID
import json
from database import get_db
from models import Product, Review, User
from schemas import CreateItem, UpdateItem, ItemSchema
from dependencies import get_current_user
from redis_client import redis_client

router = APIRouter(prefix="/products", tags=["Products"])

CACHE_KEY = "products_list"


@router.get("/items", response_model=list[ItemSchema])
async def get_all_items(db: AsyncSession = Depends(get_db)):
    cached_data = await redis_client.get(CACHE_KEY)
    if cached_data:
        return json.loads(cached_data)
    
    result = await db.execute(select(Product))
    items = result.scalars().all()
    
    items_data = [ItemSchema.model_validate(item).model_dump(mode="json") for item in items]
    await redis_client.set(CACHE_KEY, json.dumps(items_data), ex=60)
    
    return items


@router.get("/items/{item_id}", response_model=ItemSchema)
async def get_item_by_id(
    item_id: UUID, 
    db: AsyncSession = Depends(get_db)
):
    result = await db.execute(select(Product).where(Product.id == item_id))
    item = result.scalars().first()
    
    if item is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Item not found"
        )
        
    return item


@router.post("/items", response_model=ItemSchema, status_code=status.HTTP_201_CREATED)
async def create_item(
    payload: CreateItem,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    new_item = Product(
        name=payload.name,
        price=payload.price,
        stock=payload.stock
    )
    db.add(new_item)
    await db.commit()
    await db.refresh(new_item)
    
    await redis_client.delete(CACHE_KEY)
    
    return new_item


@router.put("/items/{item_id}", response_model=ItemSchema)
async def update_item(
    item_id: UUID,
    payload: UpdateItem,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    result = await db.execute(select(Product).where(Product.id == item_id))
    item = result.scalars().first()
    
    if item is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Item not found")
        
    item.name = payload.name
    item.price = payload.price
    item.stock = payload.stock
    
    await db.commit()
    await db.refresh(item)
    
    await redis_client.delete(CACHE_KEY)
    
    return item


@router.patch("/items/{item_id}", response_model=ItemSchema)
async def patch_item(
    item_id: UUID,
    payload: UpdateItem,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    result = await db.execute(select(Product).where(Product.id == item_id))
    item = result.scalars().first()
    
    if item is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Item not found")
        
    update_data = payload.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        setattr(item, key, value)
        
    await db.commit()
    await db.refresh(item)
    
    await redis_client.delete(CACHE_KEY)
    
    return item


@router.delete("/items/{item_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_item(
    item_id: UUID, 
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    result = await db.execute(select(Product).where(Product.id == item_id))
    item = result.scalars().first()
    
    if item is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="item_not_found")
    
    await db.delete(item)
    await db.commit()
    
    await redis_client.delete(CACHE_KEY)
    
    return None


# ==========================================
# 2. N+1 QUERY DEMONSTRATION
# ==========================================

@router.get("/bad")
async def get_products_bad(db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Product))
    products = result.scalars().all()
    
    response = []
    for product in products:
        reviews_result = await db.execute(select(Review).where(Review.product_id == product.id))
        reviews = reviews_result.scalars().all()
        
        response.append({
            "id": product.id,
            "name": product.name,
            "reviews_count": len(reviews)
        })
    return response


@router.get("/good")
async def get_products_good(db: AsyncSession = Depends(get_db)):
    result = await db.execute(
        select(Product).options(selectinload(Product.reviews))
    )
    products = result.scalars().all()
    
    response = []
    for product in products:
        response.append({
            "id": product.id,
            "name": product.name,
            "reviews_count": len(product.reviews)
        })
    return response