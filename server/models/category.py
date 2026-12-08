"""Category and subcategory ORM models."""

from __future__ import annotations

from sqlalchemy import ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from server.config.db.database import Base


class Category(Base):
    """Top-level product category."""

    __tablename__ = "categories"
    __table_args__ = {"schema": "prod"}

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(50), nullable=False, unique=True)

    subcategories: Mapped[list["Subcategory"]] = relationship(
        back_populates="category",
        cascade="all, delete-orphan",
    )

    def __repr__(self) -> str:
        return f"<Category id={self.id} name={self.name!r}>"


class Subcategory(Base):
    """Second-level category that groups products under a category."""

    __tablename__ = "subcategories"
    __table_args__ = {"schema": "prod"}

    id: Mapped[int] = mapped_column(primary_key=True)
    category_id: Mapped[int] = mapped_column(
        ForeignKey("prod.categories.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    name: Mapped[str] = mapped_column(String(50), nullable=False)

    category: Mapped["Category"] = relationship(back_populates="subcategories")
    products: Mapped[list["Product"]] = relationship(back_populates="subcategory")

    def __repr__(self) -> str:
        return f"<Subcategory id={self.id} name={self.name!r}>"
