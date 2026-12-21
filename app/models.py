# app/models.py
from sqlalchemy import Column, Integer, String, Boolean, DateTime, Numeric, func
from database import Base

class Adv(Base):
    __tablename__ = "advertisements"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(200), nullable=False)
    price = Column(Numeric(10,2), nullable=False)
    description = Column(String(200), nullable=True)
    author = Column(String(200), nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())


    def to_dict(self):
        '''Вспомогательный метод для преобразавание ORM объекта в словарь'''
        return {
            "id": self.id,
            "title": self.title,
            "price": self.price,
            "description": self.description,
            "author": self.author,
            "created_at": self.created_at.isoformat() if self.created_at else None
        }