from __future__ import annotations

from time import time

from altamino.api.base import AsyncBaseClass
from altamino.objects import resp


class CommunityBlogsModule(AsyncBaseClass):
	comId: str | int | None

	async def get_blog_info(self, blogId: str) -> resp.Blog:
		"""
		Get a blog by ID.

		**Parameters**
		- blogId : ID of the Blog.
		"""
		return resp.Blog(await (await self.req.make_async_request("GET", f"/x{self.comId}/s/blog/{blogId}")).json())

	async def comment_on_blog(self, blogId: str, message: str, replyTo: str | None = None) -> dict:
		"""
		Comment on a blog.

		**Parameters**
		- blogId : ID of the Blog.
		- message : The comment (Amino formatting like [C] or [B] works).
		- replyTo : ID of another comment, to answer it.
		"""
		data = {"content": message, "mediaList": [], "eventSource": "PostDetailView", "timestamp": int(time() * 1000)}
		if replyTo: data["respondTo"] = replyTo
		return await (await self.req.make_async_request("POST", f"/x{self.comId}/s/blog/{blogId}/comment", data)).json()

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