from __future__ import annotations
from altamino import exceptions
from altamino.utils.generators import WSIdGenerator

class SocketActions:
	_id_gen: WSIdGenerator

	async def ws_send(self, req_t: int, **kwargs) -> None: ...
	async def call(self, data: dict) -> None: ...

	async def create_socket_event(self, data: dict) -> None:
		"""
		send data to event handler

		**parameters**
		- data : data to send
		"""
		return await self.call(data)


	async def online(self, comId: int) -> None:
		"""
			this request will show you in the list of online users
			
			**parameters**
			- comId : id of the community
		"""
		data = {
			"actions": ["Browsing"],
			"target":f"ndc://x{comId}/",
			"ndcId":comId,
			"id": self._id_gen.next(),
		}
		await self.ws_send(req_t=304, o=data)


	async def browsing_blogs(self, comId: int, blogId: str | None = None, quizId: str | None = None) -> None:
		"""
			this request will show you in the list of blog viewers
			
			**parameters**
			- comId : id of the community
			- blogId : id of the blog
			- quizId id of the quiz
		"""
		if blogId is None and quizId is None: raise exceptions.SpecifyType
		data = {
			"actions": ["Browsing"],
			"target": f"ndc://x{comId}/blog/{blogId or quizId}",
			"ndcId":comId,
			"params": {
				"blogType": 0 if blogId else 6,
				},
			"id": self._id_gen.next(),
		}
		await self.ws_send(req_t=304, o=data)


	async def typing(self, chatId: str, comId: int | None = None) -> None:
		"""
			create the illusion of typing
			
			**parameters**
			- chatId : id of the chat
			- comId : id of the community
		"""

		data = {
			"actions": ["Typing"],
			"threadId": chatId,
			"target": f"ndc://x{comId}/chat-thread/{chatId}" if comId else f"ndc://x0/chat-thread/{chatId}",
			"params": {"threadType": 2},
			"id": self._id_gen.next(),
		}
		if comId:data["ndcId"]=comId
		await self.ws_send(req_t=304, o=data)

	async def recording(self, chatId: str, comId: int | None = None) -> None:
		"""
			create the illusion of recording audio message
			
			**parameters**
			- chatId : id of the chat
			- comId : id of the community
		"""

		data = {
			"actions": ["Recording"],
			"threadId": chatId,
			"target": f"ndc://x{comId}/chat-thread/{chatId}" if comId else f"ndc://x0/chat-thread/{chatId}",
			"params": {"threadType": 2},
			"id": self._id_gen.next(),
		}
		await self.ws_send(req_t=304, o=data)


	async def join_live_chat(self, chatId: str, comId: int | None = None, as_viewer: bool = False) -> None:
		"""
			join to live chat

			**parameters**
			- chatId : id of the chat
			- comId : id of the community
			- as_viewer : join as a viewer
		"""
		data = {
			"threadId": chatId,
			"joinRole": 2 if as_viewer else 1,
			"id": self._id_gen.next(),
		}
		if comId:data["ndcId"]=int(comId)
		await self.ws_send(req_t=112, o=data)


	async def browsing_leader_boards(self, comId: int) -> None:
		"""
			send a request that will show you in the list of those viewing the leaderboard

			**parameters**
			- comId : id of the community
		"""
		data = {
			"o": {
				"actions": ["Browsing"],
				"target": f"ndc://x{comId}/leaderboards",
				"ndcId": int(comId),
				"params": {"duration": 859},
				"id": self._id_gen.next()
			}
		}
		await self.ws_send(req_t=306, o=data)

	async def stop_typing(self, chatId: str, comId: int | None = None) -> None:
		"""
			end the "typing..." started with typing(). The server does not end it by
			itself, so call it after sending the message

			**parameters**
			- chatId : id of the chat
			- comId : id of the community
		"""

		data = {
			"actions": ["Typing"],
			"threadId": chatId,
			"target": f"ndc://x{comId}/chat-thread/{chatId}" if comId else f"ndc://x0/chat-thread/{chatId}",
			"params": {"threadType": 2},
			"id": self._id_gen.next(),
		}
		if comId:data["ndcId"]=comId
		await self.ws_send(req_t=306, o=data)

	async def start_screening_room(self, chatId: str, comId: int) -> None:
		"""
			start a screening room in a chat and become its presenter
			(the one who controls the playlist with set_screening_playlist)

			**parameters**
			- chatId : id of the chat
			- comId : id of the community
		"""
		await self.ws_send(req_t=112, o={"ndcId": int(comId), "threadId": chatId, "joinRole": 1, "id": self._id_gen.next()})
		await self.ws_send(req_t=108, o={"ndcId": int(comId), "threadId": chatId, "joinRole": 1, "channelType": 5, "id": self._id_gen.next()})


	async def fetch_live_channel(self, chatId: str, comId: int) -> None:
		"""
			ask for the channel of the live room of a chat (the answer arrives as t=201)

			**parameters**
			- chatId : id of the chat
			- comId : id of the community
		"""
		await self.ws_send(req_t=200, o={"ndcId": int(comId), "threadId": chatId, "id": self._id_gen.next()})


	async def set_screening_playlist(self, chatId: str, comId: int, videos: list, index: int = 0, playing: bool = True) -> None:
		"""
			set the playlist of the screening room (only its presenter can).
			Every member's app plays the YouTube video by itself.
			The server answers t=121 and sends the new playlist to the others as t=119

			**parameters**
			- chatId : id of the chat
			- comId : id of the community
			- videos : list of (youtubeId, title)
			- index : the video that is playing
			- playing : False to pause it
		"""
		items = []
		for videoId, title in videos:
			url = f"ytv://{videoId}"
			items.append({
				"duration": 0.0,
				"isDone": False,
				"mediaList": [[103, url, title, None, None, {"fileName": title}]],
				"title": title,
				"type": 2,
				"url": url,
			})
		playlist = {"currentItemIndex": index, "currentItemStatus": 2 if playing else 1, "items": items}
		await self.ws_send(req_t=120, o={"ndcId": int(comId), "threadId": chatId, "playlist": playlist, "id": self._id_gen.next()})


	async def get_screening_playlist(self, chatId: str, comId: int) -> None:
		"""
			ask for the playlist of the screening room (the answer arrives as t=119)

			**parameters**
			- chatId : id of the chat
			- comId : id of the community
		"""
		await self.ws_send(req_t=122, o={"ndcId": int(comId), "threadId": chatId, "id": self._id_gen.next()})


	async def leave_live_chat(self, chatId: str, comId: int) -> None:
		"""
			leave the live room of a chat

			**parameters**
			- chatId : id of the chat
			- comId : id of the community
		"""
		await self.ws_send(req_t=112, o={"ndcId": int(comId), "threadId": chatId, "joinRole": 2, "id": self._id_gen.next()})
