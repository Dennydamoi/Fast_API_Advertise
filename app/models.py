# app/models.py
from sqlalchemy import Column, Integer, String, DateTime, Numeric, func, CheckConstraint
from sqlalchemy import Uuid, ForeignKey
from database import Base

class Adv(Base):
    __tablename__ = "advertisements"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(200), nullable=False)
    price = Column(Numeric(10,2), nullable=False)
    description = Column(String(200), nullable=True)
    author = Column(String(200), nullable=False)
    user_id= Column(Integer, ForeignKey("users.id", ondelete="SET NULL"), nullable=True)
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


class User(Base):
    __tablename__ = "users"
    __table_args__ = (
        CheckConstraint("role IN ('user', 'admin')", name="ck_users_role"),
    )

    id = Column(Integer, primary_key=True)
    username = Column(String(200), unique=True, nullable=False)
    password_hash = Column(String(255), nullable=False)
    role = Column(String(10), nullable=False, server_default="user")


class Token(Base):
    __tablename__ = "tokens"

    token = Column(Uuid, primary_key=True)
    user_id = Column(
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    expires_at = Column(DateTime(timezone=True), nullable=False)
