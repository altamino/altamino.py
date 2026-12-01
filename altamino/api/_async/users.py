
from __future__ import annotations
from altamino.api.base import AsyncBaseClass
from altamino.objects import resp



class GlobalUsersModule(AsyncBaseClass):



	async def follow(self, userId: str):
		"""
		Follow an User or Multiple Users.

		**Parameters**
		- userId : ID of the User or List of IDs of the Users.
		"""
		

		return await (await self.req.make_async_request("POST", f"/g/s/user-profile/{userId}/member", headers={"Content-Type": "application/x-www-form-urlencoded"})).json()


	async def unfollow(self, userId: str):
		"""
		Unfollow an User.

		**Parameters**
		- userId : ID of the User.
		"""
		return await (await self.req.make_async_request("DELETE", f"/g/s/user-profile/{userId}/member/{self.userId}")).json()

	async def get_wallet_info(self) -> resp.WalletInfo:
		"""
		The coins of the account (the wallet is global, not per community).
		"""
		return resp.WalletInfo(await (await self.req.make_async_request("GET", "/g/s/wallet")).json())
