from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.models.post_model import Post


class PostRepository:
    def __init__(self, session:AsyncSession):
        self.session = session

    async def get_post_by_post_id(self, post_id: int) -> Post | None:
        stmt = select(Post).where(Post.id == post_id)
        result = await self.session.execute(stmt)
        return result.scalar_one_or_none()

    async def get_posts_by_user_id(self, user_id: int) -> Post | None:
        stmt = ((select(Post)
                .options(selectinload(Post.author))
                .where(Post.user_id == user_id))
                .order_by(Post.date_posted.desc()))

        result = await self.session.execute(stmt)
        return result.scalars().all()

    async def get_all_posts(self) -> Post | None :
        stmt = select(Post).options(selectinload(Post.author)).order_by(Post.date_posted.desc())
        result = await self.session.execute(stmt)
        return result.scalars().all()



