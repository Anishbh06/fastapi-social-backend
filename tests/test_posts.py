from tests.conftest import auth_header


def make_post(client, h, title="t", content="c"):
    return client.post("/posts/", json={"title": title, "content": content}, headers=h)


def test_create_requires_auth(client):
    assert client.post("/posts/", json={"title": "t", "content": "c"}).status_code == 401


def test_create_and_list_public(client):
    h = auth_header(client)
    assert make_post(client, h).status_code == 200
    r = client.get("/posts/")
    assert r.status_code == 200 and len(r.json()) == 1


def test_pagination_limits(client):
    h = auth_header(client)
    for i in range(3):
        make_post(client, h, title=f"p{i}")
    assert len(client.get("/posts/?limit=2").json()) == 2
    assert len(client.get("/posts/?skip=2").json()) == 1
    assert client.get("/posts/?limit=0").status_code == 422
    assert client.get("/posts/?limit=101").status_code == 422


def test_my_posts_only_returns_own(client):
    h1 = auth_header(client, "a@example.com")
    h2 = auth_header(client, "b@example.com")
    make_post(client, h1)
    make_post(client, h2)
    mine = client.get("/posts/me", headers=h1).json()
    assert len(mine) == 1


def test_update_own_post_partial(client):
    h = auth_header(client)
    pid = make_post(client, h, "old", "keep").json()["id"]
    r = client.put(f"/posts/{pid}", json={"title": "new"}, headers=h)
    assert r.status_code == 200
    assert r.json()["title"] == "new" and r.json()["content"] == "keep"


def test_cannot_update_or_delete_others_post(client):
    h1 = auth_header(client, "a@example.com")
    h2 = auth_header(client, "b@example.com")
    pid = make_post(client, h1).json()["id"]
    assert client.put(f"/posts/{pid}", json={"title": "x"}, headers=h2).status_code == 403
    assert client.delete(f"/posts/{pid}", headers=h2).status_code == 404
    assert len(client.get("/posts/").json()) == 1


def test_update_missing_post_404(client):
    h = auth_header(client)
    assert client.put("/posts/999", json={"title": "x"}, headers=h).status_code == 404


def test_delete_own_post(client):
    h = auth_header(client)
    pid = make_post(client, h).json()["id"]
    assert client.delete(f"/posts/{pid}", headers=h).status_code == 204
    assert client.get("/posts/").json() == []
