import unittest

from altamino.api._async.sub.blogs import CommunityBlogsModule


class FakeResponse:
    def __init__(self, value):
        self.value = value

    async def json(self):
        return self.value


class FakeRequester:
    def __init__(self, response):
        self.response = response
        self.calls = []

    async def make_async_request(self, method, path, data=None):
        self.calls.append((method, path, data))
        return FakeResponse(self.response)


class TestBlogEndpoints(unittest.IsolatedAsyncioTestCase):
    def setUp(self):
        self.client = object.__new__(CommunityBlogsModule)
        self.client.comId = 123
        self.client.req = FakeRequester({"blog": {"blogId": "blog-1", "content": "presentación"}})

    async def test_get_blog_info_returns_blog_object(self):
        blog = await self.client.get_blog_info("blog-1")

        self.assertEqual(self.client.req.calls, [("GET", "/x123/s/blog/blog-1", None)])
        self.assertEqual(blog.blogId, "blog-1")
        self.assertEqual(blog.content, "presentación")

if __name__ == "__main__":
    unittest.main()
