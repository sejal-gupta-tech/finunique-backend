from pydantic import BaseModel, ConfigDict
from typing import List, Optional

# --- IconCategory Schemas ---

class IconCategoryBase(BaseModel):
    name: str
    description: Optional[str] = None

class IconCategoryCreate(IconCategoryBase):
    pass

class IconCategoryResponse(IconCategoryBase):
    id: int

    model_config = ConfigDict(from_attributes=True)

# --- Icon Schemas ---

class IconBase(BaseModel):
    name: str
    identifier: str
    is_active: bool = True

class IconCreate(IconBase):
    category_id: int

class IconResponse(IconBase):
    id: int
    category_id: int
    
    model_config = ConfigDict(from_attributes=True)

class IconCategoryWithIconsResponse(IconCategoryResponse):
    icons: List[IconResponse] = []
