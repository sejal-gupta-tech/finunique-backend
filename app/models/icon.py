from sqlalchemy import Column, String, Boolean, ForeignKey, Integer
from sqlalchemy.orm import relationship
from app.db.base import Base

class IconCategory(Base):
    __tablename__ = "icon_categories"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, unique=True, index=True, nullable=False)
    description = Column(String, nullable=True)
    
    icons = relationship("Icon", back_populates="category", cascade="all, delete-orphan")


class Icon(Base):
    __tablename__ = "icons"

    id = Column(Integer, primary_key=True, index=True)
    category_id = Column(Integer, ForeignKey("icon_categories.id"), nullable=False)
    name = Column(String, index=True, nullable=False)
    identifier = Column(String, nullable=False) # e.g. "assets/icons/bank.png" or "Icons.account_balance"
    is_active = Column(Boolean, default=True)

    category = relationship("IconCategory", back_populates="icons")
