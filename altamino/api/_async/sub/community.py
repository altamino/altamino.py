from __future__ import annotations
from altamino.api.base import AsyncBaseClass
from altamino.objects import args, resp
from altamino import exceptions

from time import time


class CommunityModule(AsyncBaseClass):
	comId: str | int | None

	async def check_in(self, timezone: int = 0, comId: str | int | None = None) -> dict:
		"""
		Daily check-in in the community, like the button in the app.

		**Parameters**
		- timezone : Difference with UTC in minutes (for example -300 for UTC-5).
		"""
		data = {"timezone": timezone, "timestamp": int(time() * 1000)}
		return await (await self.req.make_async_request("POST", f"/x{comId or self.comId}/s/check-in", data)).json()

	async def play_lottery(self, timezone: int = 0, comId: str | int | None = None) -> dict:
		"""
		Play the check-in lottery (once a day). The prize is in ``lotteryLog.awardValue``.

		**Parameters**
		- timezone : Difference with UTC in minutes.
		"""
		data = {"timezone": timezone, "timestamp": int(time() * 1000)}
		return await (await self.req.make_async_request("POST", f"/x{comId or self.comId}/s/check-in/lottery", data)).json()

	async def get_leaderboard(self, type: int = args.LeaderboardTypes.Day, start: int = 0, size: int = 25, comId: str | int | None = None) -> list[resp.UserProfile]:
		"""
		Community leaderboard.

		**Parameters**
		- type : ``args.LeaderboardTypes`` (Day, Week, Reputation, Check, Quiz).
		- start : Where to start the list.
		- size : Size of the list.
		"""
		if type not in args.LeaderboardTypes.all: raise exceptions.WrongType(type)
		result = (await (await self.req.make_async_request("GET", f"/x{comId or self.comId}/s/community/leaderboard?rankingType={type}&start={start}&size={size}")).json())["userProfileList"]
		return [resp.UserProfile(x) for x in result]

	async def get_notices(self, status: int = 1, start: int = 0, size: int = 25, comId: str | int | None = None) -> list[dict]:
		"""
		Staff notices for the account (for example an invitation to become curator or leader).

		**Parameters**
		- status : 1 for the pending ones.
		- start : Where to start the list.
		- size : Size of the list.
		"""
		return (await (await self.req.make_async_request("GET", f"/x{comId or self.comId}/s/notice?type=usersV2&status={status}&start={start}&size={size}")).json())["noticeList"]

	async def accept_notice(self, noticeId: str, comId: str | int | None = None) -> dict:
		"""
		Accept a notice, like the "Accept" button (for example a curator invitation).
		The server only accepts it with an empty form body.

		**Parameters**
		- noticeId : ID of the notice (from ``get_notices``).
		"""
		return await (await self.req.make_async_request("POST", f"/x{comId or self.comId}/s/notice/{noticeId}/accept", headers={"Content-Type": "application/x-www-form-urlencoded"})).json()
