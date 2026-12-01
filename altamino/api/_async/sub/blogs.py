from __future__ import annotations
from altamino.api.base import AsyncBaseClass
from altamino.objects import args, resp

from time import time



class CommunityBlogsModule(AsyncBaseClass):
	comId: str | int | None

	async def delete_blog(self, blogId: str):
		"""
		Deleting blog.

		**Parameters**:
		- blogId: str
		"""
		return await (await self.req.make_async_request("DELETE", f"/x{self.comId}/s/blog/{blogId}")).json()

	async def delete_wiki(self, wikiId: str):
		"""
		Deleting wiki.

		**Parameters**:
		- wikiId: str
		"""
		return await (await self.req.make_async_request("DELETE", f"/x{self.comId}/s/item/{wikiId}")).json()

	async def post_blog(self, title: str, content: str) -> dict:
		"""
		Publish a text blog in the community.

		**Parameters**
		- title : Title of the blog.
		- content : Text of the blog. Supports the Amino format codes ([C], [B]...) and text links like [Rules|ndc://x1/blog/id].
		"""
		data = {"title": title, "content": content, "type": 0, "timestamp": int(time() * 1000)}
		return await (await self.req.make_async_request("POST", f"/x{self.comId}/s/blog", data)).json()

	async def edit_blog(self, blogId: str, title: str, content: str) -> dict:
		"""
		Change the title and text of a blog.

		**Parameters**
		- blogId : ID of the Blog.
		- title : New title.
		- content : New text.
		"""
		data = {"title": title, "content": content, "type": 0, "eventSource": "PostDetailView", "timestamp": int(time() * 1000)}
		return await (await self.req.make_async_request("POST", f"/x{self.comId}/s/blog/{blogId}", data)).json()

	async def get_recent_blogs(self, size: int = 25) -> list[resp.Blog]:
		"""
		The latest posts of the community (blogs and quick posts), from newest to oldest.

		**Parameters**
		- size : Size of the list.
		"""
		result = (await (await self.req.make_async_request("GET", f"/x{self.comId}/s/feed/blog-all?pagingType=t&size={size}")).json())["blogList"]
		return [resp.Blog(x) for x in result]

	async def get_featured_blogs(self, size: int = 25) -> list[resp.Blog]:
		"""
		The featured posts of the community (the ones the staff highlights, like the rules).

		**Parameters**
		- size : Size of the list.
		"""
		result = (await (await self.req.make_async_request("GET", f"/x{self.comId}/s/feed/featured?start=0&size={size}")).json())["featuredList"]
		return [resp.Blog(x["refObject"]) for x in result if x.get("refObject")]

	async def like_blog(self, blogId: str) -> dict:
		"""
		Like a post, like the heart in the app.

		**Parameters**
		- blogId : ID of the Blog.
		"""
		data = {"value": 4, "eventSource": "UserProfileView", "timestamp": int(time() * 1000)}
		return await (await self.req.make_async_request("POST", f"/x{self.comId}/s/blog/{blogId}/vote?cv=1.2", data)).json()

	async def unlike_blog(self, blogId: str) -> dict:
		"""
		Remove the like from a post.

		**Parameters**
		- blogId : ID of the Blog.
		"""
		return await (await self.req.make_async_request("DELETE", f"/x{self.comId}/s/blog/{blogId}/vote?eventSource=UserProfileView")).json()
