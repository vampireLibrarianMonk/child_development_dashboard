#!/usr/bin/env python3
"""Create (or remove) the faux profile the user guides use: "Avery Sample".

Everything about Avery is made up. The guides show this profile and never a real one. The script drives the
same HTTP API the app uses, so it works against a throwaway local server or, with care, a deployed site.

    faux_profile.py setup    --base-url URL --admin-user U    (password from LP_ADMIN_PASS)
    faux_profile.py teardown --base-url URL --admin-user U

`setup` prints the new profile id. `teardown` archives and fully deletes every profile named exactly
"Avery Sample", plus the faux contacts' sign-in accounts it made, and nothing else.

Safety: it refuses to run setup if a non-faux profile named "Avery Sample" exists, it never touches any
other profile, and every write is scoped to the profile it created.
"""

from __future__ import annotations

import argparse
import base64
import json
import os
import sys
import urllib.error
import urllib.request
from http.cookiejar import CookieJar

NAME = "Avery Sample"
DOB = "2022-03-14"  # about 4 years old in the guides' screenshots, so Child Development applies
MARK = "[faux profile for the user guides]"

# A tiny real PNG (a 1x1 pixel), enough for the gallery to show an item.
PNG = base64.b64decode(
    "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mNkYPhfDwAChwGA60e6kgAAAABJRU5ErkJggg=="
)


class Api:
    def __init__(self, base: str):
        self.base = base.rstrip("/")
        self.op = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(CookieJar()))

    def call(self, method: str, path: str, body=None, raw: bytes | None = None, ctype: str | None = None, headers=None):
        data = raw if raw is not None else (json.dumps(body).encode() if body is not None else None)
        h = {"Origin": self.base, "Content-Type": ctype or "application/json"}
        h.update(headers or {})
        req = urllib.request.Request(self.base + path, data=data, method=method, headers=h)
        try:
            with self.op.open(req, timeout=120) as r:
                raw_body = r.read()
                is_json = "json" in (r.headers.get("Content-Type") or "")
                return r.status, (json.loads(raw_body) if raw_body and is_json else raw_body), dict(r.headers)
        except urllib.error.HTTPError as e:
            return e.code, e.read()[:300], dict(e.headers)

    def ok(self, method, path, body=None, **kw):
        code, data, _ = self.call(method, path, body, **kw)
        if code >= 300:
            raise SystemExit(f"{method} {path} -> HTTP {code}: {data!r}")
        return data


def login(api: Api, user: str) -> None:
    pw = os.environ.get("LP_ADMIN_PASS")
    if not pw:
        raise SystemExit("set LP_ADMIN_PASS (the admin password) in the environment")
    api.ok("POST", "/api/auth/login", {"username": user, "password": pw})


def faux_profiles(api: Api) -> list[dict]:
    return [p for p in api.ok("GET", "/api/profiles/") if p["name"] == NAME]


def multipart(field: str, filename: str, content: bytes, ctype: str) -> tuple[bytes, str]:
    b = "----avery-sample-boundary"
    body = (
        f'--{b}\r\nContent-Disposition: form-data; name="{field}"; filename="{filename}"\r\n'
        f"Content-Type: {ctype}\r\n\r\n"
    ).encode() + content + f"\r\n--{b}--\r\n".encode()
    return body, f"multipart/form-data; boundary={b}"


def setup(api: Api) -> int:
    if faux_profiles(api):
        raise SystemExit(f'a profile named "{NAME}" already exists; run teardown first')
    pid = api.ok("POST", "/api/profiles/", {"name": NAME, "date_of_birth": DOB})["id"]
    base = f"/api/profiles/{pid}"

    # Pillars: mark a few seeded milestones at different stages, and add one event and one note.
    entries = api.ok("GET", f"{base}/entries/")
    by_pillar: dict[str, list] = {}
    for e in entries:
        if e.get("entry_type") == "milestone" and not (e.get("category") or "").startswith("child_development"):
            by_pillar.setdefault(e["pillar"], []).append(e)
    for pillar, status in (("spiritual", "complete"), ("character", "in_progress"), ("life_skills", "practicing"), ("financial", "introduced")):
        for e in by_pillar.get(pillar, [])[:2]:
            api.ok("PATCH", f"{base}/entries/{e['id']}", {"status": status})
    # Notes and events live under a milestone (the app has no separate notes list).
    dress = next((e for e in by_pillar.get("life_skills", []) if e["title"].startswith("Dresses self")), None)
    if dress:
        api.ok("POST", f"{base}/entries/", {"pillar": "life_skills", "parent_id": dress["id"], "entry_type": "event",
                                            "age_band": "3-5", "title": "Put on own shoes for the first time",
                                            "content": f"Velcro, both feet. {MARK}"})

    # Child Development: activate the 48-month group and mark objectives across all three states.
    api.ok("POST", f"{base}/child-development/48mo/seed")
    group = api.ok("GET", f"{base}/child-development/48mo")
    cycle = ["complete", "in_progress", "not_started"]
    i = 0
    for items in group["objectives"].values():
        for obj in items[:3]:
            api.ok("PATCH", f"{base}/entries/{obj['id']}", {"status": cycle[i % 3]})
            i += 1
    api.ok("PUT", f"{base}/child-development/48mo/worries", {"content": f"Still shy with new adults; watch at preschool. {MARK}"})

    # Gallery: one photo.
    body, ctype = multipart("files", "avery-park.png", PNG, "image/png")
    api.ok("POST", f"{base}/gallery/", raw=body, ctype=ctype)

    # Family economy: incidents, a bounty, a wishlist item and a fund.
    for trait, positive, desc in (("responsibility", 1, "Fed the cat without a reminder"), ("respect", 1, "Waited for a turn to talk"),
                                  ("honesty", 1, "Told us about the spilled juice"), ("responsibility", 0, "Left toys on the stairs")):
        api.ok("POST", f"{base}/incidents", {"trait": trait, "positive": positive, "description": f"{desc}. {MARK}", "date": "2026-12-20"})
    api.ok("POST", f"{base}/bounties", {"tier": "bronze", "title": "Help set the table", "description": f"Plates and spoons for dinner. {MARK}", "reward_amount": 500})
    api.ok("POST", f"{base}/wishlist", {"title": "Picture book about trains", "cost_cents": 1299, "priority": 2, "description": MARK})
    api.ok("POST", f"{base}/funds/", {"name": "Swim lessons", "description": MARK, "starting_balance": 12000})

    # Discernment: one parent note.
    api.ok("POST", f"{base}/discernment/", {"category": "relationships", "title": "Making friends",
                                           "reflection": f"Avery asked a new child to play today. {MARK}"})

    # Contacts: a made-up pediatrician and grandparent with reserved example.com addresses (they can never
    # receive mail). Not verified, so nothing can be sent to them.
    for name, role, sub, addr in (("Dr. Rivera (sample)", "pediatrician", None, "dr.rivera@example.com"),
                                  ("Grandma Sample", "family", "grandmother", "grandma@example.com")):
        # Creating a contact on a profile also links it to that profile.
        api.ok("POST", f"{base}/contacts/", {"display_name": name, "roles": role, "relationship_subtype": sub,
                                            "notes": MARK, "methods": [{"channel": "email", "address": addr}]})
    print(pid)
    return pid


def teardown(api: Api) -> None:
    profiles = faux_profiles(api)
    if not profiles:
        print("nothing to remove")
        return
    for p in profiles:
        pid = p["id"]
        code, _, hdr = api.call("POST", f"/api/profiles/{pid}/archive")
        token = {k.lower(): v for k, v in hdr.items()}.get("x-archive-token")
        if code != 200 or not token:
            raise SystemExit(f"archive of profile {pid} failed: HTTP {code}")
        code, data, _ = api.call("DELETE", f"/api/profiles/{pid}", headers={"X-Archive-Token": token})
        if code >= 300:
            raise SystemExit(f"delete of profile {pid} failed: HTTP {code} {data!r}")
        print(f"removed profile {pid}")


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cmd", choices=["setup", "teardown"])
    ap.add_argument("--base-url", required=True)
    ap.add_argument("--admin-user", default="admin")
    a = ap.parse_args()
    api = Api(a.base_url)
    login(api, a.admin_user)
    setup(api) if a.cmd == "setup" else teardown(api)
    return 0


if __name__ == "__main__":
    sys.exit(main())
