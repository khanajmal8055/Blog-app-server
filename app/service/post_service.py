from sqlalchemy.ext.asyncio import AsyncSession

from app.models.post_model import Post
from app.repository.post_repo import PostRepository


class PostService:
    def __init__(self, session: AsyncSession):
        self.session = session
        self.posts = PostRepository(session)

    async def create_post(self, title: str, content: str, user_id: int):
        post = Post(
            title=title,
            content=content,
            user_id=user_id
        )

        self.session.add(post)
        await self.session.commit()
        await self.session.refresh(post, attribute_names=["author"])
        return post

