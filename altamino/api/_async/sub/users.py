
from __future__ import annotations
from altamino.api.base import AsyncBaseClass
from altamino.objects import args, resp
from altamino import exceptions
from altamino.utils.generators import Generator

from uuid import uuid4
from time import time


class CommunityUsersModule(AsyncBaseClass):
	comId: str | int | None

	async def follow(self, userId: str | list):
		"""
		Follow an User or Multiple Users.

		**Parameters**
		- userId : ID of the User or List of IDs of the Users.
		"""
		
		if isinstance(userId, str):
			return await (await self.req.make_async_request("POST", f"/x{self.comId}/s/user-profile/{userId}/member", headers={"Content-Type": "application/x-www-form-urlencoded"})).json()
		elif isinstance(userId, list):
			#the server has no endpoint to follow several users at once ("Function does not
			#exists"), so they are followed one by one
			return [await self.follow(uid) for uid in userId]
		else: raise exceptions.WrongType(f"userId: {type(userId)}")

	async def unfollow(self, userId: str):
		"""
		Unfollow an User.

		**Parameters**
		- userId : ID of the User.
		"""
		return await (await self.req.make_async_request("DELETE", f"/x{self.comId}/s/user-profile/{userId}/member/{self.userId}")).json()

	async def block(self, userId: str):
		"""
		Block an User.

		**Parameters**
		- userId : ID of the User.
		"""
		return await (await self.req.make_async_request("POST",  f"/x{self.comId}/s/block/{userId}")).json()

	async def unblock(self, userId: str):
		"""
		Unblock an User.

		**Parameters**
		- userId : ID of the User.
		"""
		return await (await self.req.make_async_request("DELETE",  f"/x{self.comId}/s/block/{userId}")).json()


	async def get_all_users(self, type: str = args.UsersTypes.Recent, start: int = 0, size: int = 25) -> list[resp.UserProfile]:
		"""
		Get info about all members.

		**Parameters**
		- type: str
			- use ``amino.arguments.UsersTypes``
		- start: int = 0
			- start pos
		- size: int = 25
			- how much you want to get
		"""
		if type not in args.UsersTypes.all:raise exceptions.WrongType(f"type: {type} not in {args.UsersTypes.all}")
		result = (await (await self.req.make_async_request("GET", f"/x{self.comId}/s/user-profile?type={type}&start={start}&size={size}")).json())["userProfileList"]
		return [resp.UserProfile(x) for x in result]


	async def get_user_info(self, userId: str) -> resp.UserProfile:
		"""
		Information of an User.

		**Parameters**
		- userId : ID of the User.
		"""
		return resp.UserProfile(await (await self.req.make_async_request("GET", f"/x{self.comId}/s/user-profile/{userId}")).json())

	async def search_users(self, nickname: str, start: int = 0, size: int = 25) -> list[resp.UserProfile]:
		"""
		Searching users by nickname.

		**Parameters**
		- nickname : user nickname
		- start : Where to start the list.
		- size : Size of the list.
		"""
		result = (await (await self.req.make_async_request("GET", f"/x{self.comId}/s/user-profile?type=name&q={nickname}&start={start}&size={size}")).json())["userProfileList"]
		return [resp.UserProfile(x) for x in result]

	async def comment_on_wall(self, userId: str, message: str, replyTo: str | None = None) -> dict:
		"""
		Comment on the wall of a profile.

		**Parameters**
		- userId : ID of the User.
		- message : The comment (Amino formatting like [C] or [B] works).
		- replyTo : ID of another comment, to answer it.
		"""
		data = {"content": message, "mediaList": [], "eventSource": "UserProfileView", "timestamp": int(time() * 1000)}
		if replyTo: data["respondTo"] = replyTo
		return await (await self.req.make_async_request("POST", f"/x{self.comId}/s/user-profile/{userId}/comment", data)).json()

	async def get_wall_comments(self, userId: str, sorting: str = "newest", start: int = 0, size: int = 25) -> list[resp.Comment]:
		"""
		Comments on the wall of a profile.

		**Parameters**
		- userId : ID of the User.
		- sorting : "newest", "oldest" or "vote".
		- start : Where to start the list.
		- size : Size of the list.
		"""
		result = (await (await self.req.make_async_request("GET", f"/x{self.comId}/s/user-profile/{userId}/comment?sort={sorting}&start={start}&size={size}")).json())["commentList"]
		return [resp.Comment(x) for x in result]

	async def edit_bio(self, content: str, userId: str | None = None) -> dict:
		"""
		Change the bio (the text of the profile) in this community.

		**Parameters**
		- content : The new bio.
		- userId : ID of the User (by default, the account).
		"""
		data = {"content": content, "timestamp": int(time() * 1000)}
		return await (await self.req.make_async_request("POST", f"/x{self.comId}/s/user-profile/{userId or self.userId}", data)).json()

	async def set_online_status(self, online: bool = True, duration: int = 86400) -> dict:
		"""
		The "online" switch of the profile (the green dot). Being in the list of online
		members is separate: it goes through the websocket (``online()``).

		**Parameters**
		- online : True to show as online, False to hide it.
		- duration : Seconds it lasts.
		"""
		data = {"onlineStatus": 1 if online else 2, "duration": duration, "timestamp": int(time() * 1000)}
		return await (await self.req.make_async_request("POST", f"/x{self.comId}/s/user-profile/{self.userId}/online-status", data)).json()
