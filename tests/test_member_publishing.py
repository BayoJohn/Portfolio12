"""Integration checks against a fixture that models the community table contract."""
from copy import deepcopy
from io import BytesIO
import json
import unittest
from unittest.mock import patch

from PIL import Image

import test_publishing as fixtures
from editorial.backend import ServiceError, now

publishing = fixtures.publishing
MEMBER = fixtures.MEMBER
OTHER = "c7000000-0000-4000-a000-000000000012"
ID = "c7000000-0000-4000-a000-000000000070"


class CommunityFixture(fixtures.ProviderFixture):
    accounts_ready = True
    community_ready = True

    def __init__(self):
        super().__init__()
        self.community = {}
        self.member = {"id": MEMBER, "email": fixtures.MEMBER_EMAIL, "email_confirmed_at": "confirmed"}
        self.member_password = "fixture-password"
        for person, username in ((MEMBER, "writer"), (OTHER, "other"), (fixtures.ADMIN, "editor")):
            self.profiles[person] = {"user_id": person, "username": username, "display_name": username.title(),
                                     "avatar_url": "", "biography": "Profile bio", "interests": "",
                                     "created_at": "2026-11-10"}

    def user(self, token):
        if token == "other-token":
            return {"id": OTHER, "email_confirmed_at": "confirmed"}
        return super().user(token)

    def image(self, image_id, method="GET", data=None, *, owner=None):
        key = (owner, image_id)
        if method == "POST":
            self.images[key] = data
        elif method == "DELETE":
            self.images.pop(key, None)
        elif key in self.images:
            return self.images[key]
        else:
            raise ServiceError(404)

    def community_articles(self, method="GET", *, query=None, token=None, data=None):
        query = query or {}
        user = self.user(token).get("id") if token else None
        if method == "POST":
            if not user or data["id"] in self.community:
                raise ServiceError(409)
            row = {"author_id": user, "state": "draft", "reason": "", "snapshot": None, "image_key": None,
                   "updated_at": now().isoformat(), **data}
            self.community[row["id"]] = row
            return [deepcopy(row)]
        rows = list(self.community.values())
        if user:
            rows = [r for r in rows if r["author_id"] == user]
        for field in ("id", "author_id", "image_key", "updated_at", "state"):
            if field in query:
                rows = [r for r in rows if query[field] == "eq." + str(r.get(field))]
        if query.get("offset", 0) > 0:
            return []
        if query.get("snapshot") == "not.is.null":
            rows = [r for r in rows if r["snapshot"]]
        if query.get("or"):
            rows = [r for r in rows if r["snapshot"] or r["state"] == "review"]
        if "profile.username" in query:
            rows = [r for r in rows if query["profile.username"] == "eq." + self.profiles[r["author_id"]]["username"]]
        if "snapshot->>image_key" in query:
            rows = [r for r in rows if query["snapshot->>image_key"] == "eq." + str(r["snapshot"]["image_key"])]
        if method == "PATCH":
            for row in rows:
                row.update(updated_at=now().isoformat())
                if token:
                    if row["state"] == "review":
                        raise ServiceError(403)
                    row.update({**data, "state": data.get("state", "draft")})
                else:
                    row.update(state=data["state"], reason=data["reason"])
                    if row["state"] == "published":
                        row["snapshot"] = {**{key: row[key] for key in
                                           ("title", "body", "summary", "image_key", "image_alt", "tags", "updated_at")},
                                           "category": self.cats[row["category_id"]],
                                           "published_at": row["updated_at"]}
                    elif row["state"] == "draft":
                        row["snapshot"] = None
        if method == "DELETE":
            for row in rows:
                del self.community[row["id"]]
        return [{**deepcopy(row), "profile": self.profiles[row["author_id"]]} for row in rows]


class MemberPublishingTest(unittest.TestCase):
    request = fixtures.PublishingTest.request
    signin = fixtures.PublishingTest.signin

    def setUp(self):
        self.service = CommunityFixture()
        mock = patch.object(publishing, "Backend", return_value=self.service)
        mock.start()
        self.addCleanup(mock.stop)
        self.cookie = ""
        status, headers, _ = self.request("/account/sign-in/?next=create",
                                          {"email": fixtures.MEMBER_EMAIL, "password": "fixture-password",
                                           "next": "create"})
        self.assertEqual((status, headers["Location"]), (303, "/account/articles/new/"))
        self.writer = headers["Set-Cookie"].split(";")[0]
        _, _, _, response_headers = publishing.start_session(
            self.service, {"user": {"id": OTHER}, "expires_in": 3600, "access_token": "other-token"},
            name=publishing.READER_SESSION, purpose="reader", path="/"
        )
        self.other = dict(response_headers)["Set-Cookie"].split(";")[0]

    def test_draft_review_public_snapshot_and_moderation(self):
        path = f"/account/articles/{ID}/"
        queue = f"/admin/community/{ID}/"
        self.assertEqual(self.request("/account/articles/new/")[1]["Location"], "/account/sign-in/?next=create")
        self.assertIn(b'"memberPublishing":true', self.request("/account/status/")[2])
        self.assertNotIn(b'href="/account/articles/new/"', self.request("/")[2])
        data = {"article_id": ID, "title": "Member write-up", "summary": "A useful member article",
                "body": "## Example\n\n<script>bad()</script>\n\n![Example](https://example.test/inline.webp)",
                "category_id": fixtures.CATEGORY, "tags": "linux, coding", "image_alt": "Cover image",
                "state": "published", "author_id": OTHER}
        status, _, payload = self.request("/account/articles/new/", data, cookie=self.writer, accept="application/json")
        self.assertEqual(status, 200)
        self.assertEqual(json.loads(payload)["path"], path)
        row = self.service.community[ID]
        self.assertEqual((row["state"], row["author_id"]), ("draft", MEMBER))
        public = f'/community/{row["slug"]}/'
        self.assertEqual(self.request(public)[0], 404)
        self.assertEqual(self.request(path, cookie=self.other)[0], 404)
        self.assertEqual(self.request(path, data, cookie=self.other)[0], 404)
        self.assertEqual(self.request(path + "preview/", cookie=self.other)[0], 404)
        self.assertEqual(self.request(queue, {"decision": "published"}, cookie=self.writer)[0], 303)
        self.assertEqual(self.request(path, {**data, "version": "stale"}, cookie=self.writer)[0], 409)
        self.assertEqual(self.request(path, {**data, "version": row["updated_at"]},
                                      cookie=self.writer, upload=b"<svg/>")[0], 400)
        image = BytesIO()
        Image.new("RGB", (9, 36)).save(image, "PNG")
        self.assertEqual(self.request(path, {**data, "version": row["updated_at"], "intent": "submit"},
                                      cookie=self.writer, upload=image.getvalue())[0], 303)
        self.assertEqual(row["state"], "review")
        media = f'/community-media/{row["image_key"]}.webp'
        private_media = f'/account/article-media/{row["image_key"]}.webp'
        self.assertEqual(self.request(media)[0], 404)
        self.assertEqual(self.request(private_media, cookie=self.other)[0], 404)
        self.assertEqual(self.request(private_media, cookie=self.writer)[0], 200)
        preview = self.request(path + "preview/", cookie=self.writer)[2]
        self.assertNotIn(b"<script>bad()", preview)
        self.assertIn(b"https://example.test/inline.webp", preview)
        self.assertNotIn(b"Member write-up", self.request("/search/")[2])

        self.signin()
        self.assertIn(b"Community moderation", self.request("/admin/")[2])
        self.assertIn(b"Member write-up", self.request("/admin/community/")[2])
        row["author_id"] = fixtures.ADMIN
        self.assertEqual(self.request(queue, {"decision": "published", "version": row["updated_at"]})[0], 403)
        row["author_id"] = MEMBER
        self.assertEqual(self.request(queue, {"decision": "changes", "version": row["updated_at"]})[0], 400)
        self.assertEqual(self.request(queue, {"decision": "changes", "reason": "Add detail",
                                              "version": row["updated_at"]})[0], 303)
        self.assertIn(b"Add detail", self.request(path, cookie=self.writer)[2])
        self.assertEqual(self.request(path, {**data, "version": row["updated_at"], "intent": "submit"},
                                      cookie=self.writer)[0], 303)
        self.assertEqual(self.request(queue, {"decision": "rejected", "reason": "Needs a stronger source",
                                              "version": row["updated_at"]})[0], 303)
        self.assertIn(b"Needs a stronger source", self.request(path, cookie=self.writer)[2])
        self.assertEqual(self.request(path, {**data, "version": row["updated_at"], "intent": "submit"},
                                      cookie=self.writer)[0], 303)
        self.assertEqual(self.request(queue, {"decision": "published", "version": row["updated_at"]})[0], 303)
        self.assertNotIn(public.encode(), self.request("/")[2])
        for url in ("/ai/", "/search/", "/members/writer/", public, "/sitemap.xml"):
            status, headers, body = self.request(url, cookie="")
            self.assertEqual(status, 200, url)
            self.assertEqual(headers["Cache-Control"], "private, no-store")
            self.assertIn(public.encode(), body)
        self.assertEqual(self.request(media, cookie="")[0], 200)
        self.assertIn(b"Community contribution", self.request(public)[2])
        self.assertIn(b'href="../../members/writer/"', self.request(public)[2])
        self.assertEqual(self.request(path, {**data, "title": "Private revision", "version": row["updated_at"]},
                                      cookie=self.writer)[0], 303)
        self.assertNotIn(b"Private revision", self.request(public)[2])
        self.assertIn(b"Member write-up", self.request(public)[2])
        self.assertNotIn(b"Private revision", self.request(queue)[2])
        self.assertNotIn(b"Private revision", self.request(queue + "preview/")[2])
        self.assertEqual(self.request(path + "delete/", {"version": row["updated_at"]}, cookie=self.writer)[0], 409)
        self.assertEqual(self.request(queue, {"decision": "draft", "reason": "Removed",
                                              "version": row["updated_at"]})[0], 303)
        self.assertEqual(self.request(public)[0], 404)
        self.assertEqual(self.request(media)[0], 404)
        self.assertNotIn(public.encode(), self.request("/members/writer/")[2])
        self.assertEqual(self.request(path + "delete/", {"version": row["updated_at"]}, cookie=self.writer)[0], 303)
        self.assertEqual(self.request(path, cookie=self.writer)[0], 404)
