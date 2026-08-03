from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List, Optional

from app.db.session import get_db
from app.schemas.icon import IconResponse, IconCategoryResponse, IconCreate, IconCategoryCreate
from app.services.icon_service import IconService

router = APIRouter(prefix="/icons", tags=["Icons"])

@router.get("/categories", response_model=List[IconCategoryResponse])
async def get_icon_categories(db: AsyncSession = Depends(get_db)):
    service = IconService(db)
    return await service.get_all_categories()

@router.get("/", response_model=List[IconResponse])
async def get_icons(
    category_id: Optional[int] = Query(None, description="Filter by category ID"),
    db: AsyncSession = Depends(get_db)
):
    service = IconService(db)
    return await service.get_icons(category_id=category_id)

@router.post("/categories", response_model=IconCategoryResponse, status_code=201)
async def create_icon_category(
    category: IconCategoryCreate, 
    db: AsyncSession = Depends(get_db)
):
    service = IconService(db)
    return await service.create_category(category)

@router.post("/", response_model=IconResponse, status_code=201)
async def create_icon(
    icon: IconCreate, 
    db: AsyncSession = Depends(get_db)
):
    service = IconService(db)
    return await service.create_icon(icon)
