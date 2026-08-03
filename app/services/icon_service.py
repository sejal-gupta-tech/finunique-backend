from sqlalchemy.ext.asyncio import AsyncSession
from typing import List, Optional
from fastapi import HTTPException

from app.repositories.icon_repository import IconRepository
from app.schemas.icon import IconCreate, IconCategoryCreate
from app.models.icon import Icon, IconCategory

class IconService:
    def __init__(self, db: AsyncSession):
        self.db = db
        self.repo = IconRepository(db)

    async def get_all_categories(self) -> List[IconCategory]:
        return await self.repo.get_categories()

    async def get_icons(self, category_id: Optional[int] = None) -> List[Icon]:
        return await self.repo.get_icons(category_id)

    async def create_category(self, category: IconCategoryCreate) -> IconCategory:
        db_category = await self.repo.create_category(category)
        await self.db.commit()
        await self.db.refresh(db_category)
        return db_category

    async def create_icon(self, icon: IconCreate) -> Icon:
        # verify category exists
        category = await self.repo.get_category_by_id(icon.category_id)
        if not category:
            raise HTTPException(status_code=404, detail="Category not found")
        
        db_icon = await self.repo.create_icon(icon)
        await self.db.commit()
        await self.db.refresh(db_icon)
        return db_icon
