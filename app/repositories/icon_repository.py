from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy.orm import selectinload
from typing import List, Optional

from app.models.icon import Icon, IconCategory
from app.schemas.icon import IconCreate, IconCategoryCreate

class IconRepository:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def get_categories(self) -> List[IconCategory]:
        result = await self.db.execute(select(IconCategory))
        return result.scalars().all()

    async def get_category_by_id(self, category_id: int) -> Optional[IconCategory]:
        result = await self.db.execute(
            select(IconCategory).where(IconCategory.id == category_id)
        )
        return result.scalars().first()

    async def get_icons(self, category_id: Optional[int] = None) -> List[Icon]:
        query = select(Icon)
        if category_id is not None:
            query = query.where(Icon.category_id == category_id)
        
        result = await self.db.execute(query)
        return result.scalars().all()

    async def create_category(self, category: IconCategoryCreate) -> IconCategory:
        db_category = IconCategory(name=category.name, description=category.description)
        self.db.add(db_category)
        await self.db.flush()
        return db_category

    async def create_icon(self, icon: IconCreate) -> Icon:
        db_icon = Icon(
            category_id=icon.category_id,
            name=icon.name,
            identifier=icon.identifier,
            is_active=icon.is_active
        )
        self.db.add(db_icon)
        await self.db.flush()
        return db_icon
