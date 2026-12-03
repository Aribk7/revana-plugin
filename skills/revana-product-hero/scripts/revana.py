#!/usr/bin/env python3
"""Revana API helper for the revana-product-hero skill (the same file as in revana-podcast-ad). Python 3.8+, standard library only.

Key: REVANA_API_KEY env var, or the file ~/.config/revana/api_key (one line).
Get one at https://revana.si/dashboard (API keys).

  revana.py check                         key works? prints balance
  revana.py balance
  revana.py voices [model]                ElevenLabs voices on Revana
  revana.py upload <file>                 -> prints a reference URL (free, 14 days)
  revana.py quote <request.json>          price before spending (free)
  revana.py gen <request.json> <out-file> [--name NAME]
                                          quote, submit, poll, download. Safe to re-run:
                                          same NAME -> same Idempotency-Key -> never billed twice.
  revana.py batch <plan.json> <out-dir> [--yes] [--parallel N]
                                          quote every job in a plan, print the total, then run
                                          them all (asks first unless --yes). Skips jobs whose
                                          output file already exists.

A request.json is the body of POST /v1/generations, e.g.
  {"model": "seedance-2.5", "input": {"prompt": "...", "image_url": "...", "duration": 5,
   "resolution": "720p", "aspect_ratio": "9:16", "audio": true}}
A plan.json is {"project": "my-reel", "jobs": [{"name": "s01", "out": "clips/s01.mp4", "request": {...}}]}
"""
import concurrent.futures as cf
import hashlib
import json
import mimetypes
import os
import sys
import time
import urllib.error
import urllib.request

API = os.environ.get("REVANA_API_BASE", "https://api.revana.si/v1")
UA = "revana-product-hero-skill/1.0"


def key():
    k = os.environ.get("REVANA_API_KEY", "").strip()
    if not k:
        p = os.path.expanduser("~/.config/revana/api_key")
        if os.path.exists(p):
            k = open(p).read().strip()
    if not k:
        sys.exit(
            "No Revana API key.\n"
            "1. Go to https://revana.si, sign in and open Dashboard -> API keys -> Create key.\n"
            "2. Save it:  mkdir -p ~/.config/revana && pbpaste > ~/.config/revana/api_key && chmod 600 ~/.config/revana/api_key\n"
            "   (or export REVANA_API_KEY=sr_live_...)\n"
            "3. Run this again."
        )
    return k


def call(method, path, body=None, headers=None, retries=4):
    h = {"Authorization": f"Bearer {key()}", "Content-Type": "application/json", "User-Agent": UA}
    h.update(headers or {})
    data = json.dumps(body).encode() if body is not None else None
    for attempt in range(retries + 1):
        req = urllib.request.Request(API + path, data=data, method=method, headers=h)
        try:
            with urllib.request.urlopen(req, timeout=120) as r:
                return json.load(r)
        except urllib.error.HTTPError as e:
            raw = e.read().decode(errors="replace")
            if e.code in (429, 503) or e.code >= 500:
                if attempt < retries:
                    time.sleep(float(e.headers.get("Retry-After") or 5 * (attempt + 1)))
                    continue
            try:
                err = json.loads(raw).get("error", {})
            except ValueError:
                err = {"message": raw[:300]}
            hint = {
                401: " (bad key: make a new one at https://revana.si/dashboard)",
                402: " (not enough credit: top up at https://revana.si/dashboard)",
            }.get(e.code, "")
            raise SystemExit(f"Revana {e.code} {err.get('code', '')}: {err.get('message', raw[:300])}{hint}")
        except (urllib.error.URLError, TimeoutError) as e:
            if attempt < retries:
                time.sleep(5 * (attempt + 1))
                continue
            raise SystemExit(f"network error on {path}: {e}")


def idem(name, body):
    # Revana matches the key against the whole body (price cap included), so hash all of it.
    digest = hashlib.sha256(json.dumps(body, sort_keys=True).encode()).hexdigest()[:16]
    return f"rvv-{name}-{digest}"[:200]


def download(gid, out):
    """GET /generations/{id}/content redirects to storage; follow it WITHOUT our key."""
    class NoRedirect(urllib.request.HTTPRedirectHandler):
        def redirect_request(self, *a, **k):
            return None

    req = urllib.request.Request(f"{API}/generations/{gid}/content",
                                 headers={"Authorization": f"Bearer {key()}", "User-Agent": UA})
    try:
        data = urllib.request.build_opener(NoRedirect).open(req, timeout=300).read()
    except urllib.error.HTTPError as e:
        if e.code not in (301, 302, 303, 307, 308):
            raise SystemExit(f"download {gid}: HTTP {e.code}")
        data = urllib.request.urlopen(urllib.request.Request(e.headers["Location"], headers={"User-Agent": UA}),
                                      timeout=300).read()
    os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
    with open(out, "wb") as f:
        f.write(data)


def quote(body):
    return call("POST", "/generations/quote", body)


def generate(body, out, name=None, log=print):
    """Submit (or resume) one generation and download it. The generation id is kept in
    <out>.pending.json until the file is downloaded, so a re-run picks up the same job and
    never pays twice."""
    name = name or os.path.splitext(os.path.basename(out))[0]
    pending = out + ".pending.json"
    os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
    g = None
    if os.path.exists(pending):
        saved = json.load(open(pending))
        g = call("GET", f"/generations/{saved['id']}")
        if g["status"] == "failed":
            os.remove(pending)
            g = None
        else:
            body = saved["body"]
            log(f"{name}: resuming {g['id']} ({g['status']})")
    if g is None:
        body = dict(body)
        if "max_cost_usd" not in body:
            q = quote(body)
            body["max_cost_usd"] = q.get("reserved_usd") or q.get("quoted_usd")
        g = call("POST", "/generations", body, {"Idempotency-Key": idem(name + "-" + str(int(time.time())), body)})
        with open(pending, "w") as f:
            json.dump({"id": g["id"], "body": body}, f)
        log(f"{name}: submitted {g['id']} ({body['model']})")
    gid, t0 = g["id"], time.time()
    while g["status"] not in ("succeeded", "failed"):
        time.sleep(6 if body["model"].startswith(("elevenlabs", "nano", "seedream", "flux")) else 12)
        g = call("GET", f"/generations/{gid}")
        if time.time() - t0 > 45 * 60:
            raise SystemExit(f"{name}: still {g['status']} after 45 min ({gid}); re-run the same command later to keep waiting; it will not be billed twice")
    if g["status"] == "failed":
        e = g.get("error") or {}
        os.remove(pending)
        raise SystemExit(f"{name}: FAILED {gid} {e.get('code')}: {e.get('message')} (not charged)")
    download(gid, out)
    os.remove(pending)
    with open(out + ".json", "w") as f:
        json.dump({"request": body, "generation": g}, f, indent=1)
    log(f"{name}: ok {gid} ${g.get('cost_usd')} {int(time.time() - t0)}s -> {out}")
    return g


def main():
    sys.stdout.reconfigure(line_buffering=True)
    a = sys.argv[1:]
    if not a or a[0] in ("-h", "--help"):
        print(__doc__)
        return
    cmd = a[0]
    if cmd in ("check", "balance"):
        b = call("GET", "/balance")
        print(f"Revana key OK. Available ${b.get('available_usd')} (held ${b.get('held_usd')}, spent ${b.get('spent_usd')})")
        if cmd == "check" and float(b.get("available_usd") or 0) < 1:
            print("Balance is low. Top up at https://revana.si/dashboard before generating.")
    elif cmd == "voices":
        model = a[1] if len(a) > 1 else "elevenlabs-multilingual-v2"
        with urllib.request.urlopen(urllib.request.Request(API + "/models", headers={"User-Agent": UA}), timeout=60) as r:
            d = json.load(r)
        for m in d.get("data", d):
            if m.get("id") == model:
                for v in m.get("options", {}).get("voices", []):
                    print(f"{v['id']}  {v['name']:<16} {v.get('description', '')}")
    elif cmd == "upload":
        f = a[1]
        data = open(f, "rb").read()
        ct = mimetypes.guess_type(f)[0] or "application/octet-stream"
        u = call("POST", "/uploads", {"content_type": ct, "bytes": len(data), "filename": os.path.basename(f)})
        req = urllib.request.Request(u["upload_url"], data=data, method="PUT", headers=u.get("upload_headers") or {})
        urllib.request.urlopen(req, timeout=300).read()
        print(u["url"])
    elif cmd == "quote":
        q = quote(json.load(open(a[1])))
        print(json.dumps(q, indent=1))
    elif cmd == "gen":
        name = a[a.index("--name") + 1] if "--name" in a else None
        generate(json.load(open(a[1])), a[2], name)
    elif cmd == "batch":
        plan = json.load(open(a[1]))
        outdir = a[2]
        par = int(a[a.index("--parallel") + 1]) if "--parallel" in a else 6
        jobs = [j for j in plan["jobs"] if not os.path.exists(os.path.join(outdir, j["out"]))]
        if not jobs:
            print("Nothing to do: every output already exists.")
            return
        total, reserved = 0.0, 0.0
        for j in jobs:
            q = quote(j["request"])
            j["request"].setdefault("max_cost_usd", q.get("reserved_usd") or q.get("quoted_usd"))
            total += float(q.get("quoted_usd") or 0)
            reserved += float(j["request"]["max_cost_usd"] or 0)
            print(f"  {j['name']:<12} {j['request']['model']:<20} ${q.get('quoted_usd')}")
        bal = call("GET", "/balance")
        print(f"{len(jobs)} jobs: about ${total:.2f} (at most ${reserved:.2f}). Available: ${bal.get('available_usd')}")
        if "--yes" not in a:
            if input("Run them? [y/N] ").strip().lower() != "y":
                return
        project = plan.get("project", "rvv")
        with cf.ThreadPoolExecutor(par) as ex:
            futs = {ex.submit(generate, j["request"], os.path.join(outdir, j["out"]), f"{project}-{j['name']}"): j
                    for j in jobs}
            failed = []
            for f in cf.as_completed(futs):
                try:
                    f.result()
                except SystemExit as e:
                    failed.append(futs[f]["name"])
                    print(e)
        if failed:
            sys.exit(f"{len(failed)} failed: {', '.join(failed)}. Fix the prompt or re-run; finished jobs are skipped.")
    else:
        sys.exit(f"unknown command {cmd}; see --help")


if __name__ == "__main__":
    main()
