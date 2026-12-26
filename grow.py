"""Add a skill to the live tree, or mark one as used, and publish it.
  python grow.py add AREA "Name" "What it does, in one plain line." [--used]     areas: soft reel sell safe flow mind
  python grow.py used "Name"
  python grow.py area ID "Name" "One plain line."      a new type of thing: it gets its own neuron
  python grow.py check                                 names skills installed here that nobody has put on the page yet
  python grow.py seen FOLDER ...                       this folder is on the page now, or is private and stays off it
Public page: never put client names, private book skills, keys, paths or internal details here."""
import datetime as dt, json, pathlib, re, subprocess as sp, sys
R = pathlib.Path(__file__).parent; F = R / "tree.json"; sys.stdout.reconfigure(encoding="utf-8")
PRIVATE = re.compile(r"[A-Za-z]:[\\/]|@|https?://|\b(sk|ghp|AIza)[-_A-Za-z0-9]{8,}|\d{10}", re.I)


def git(*a): return sp.run(["git", "-C", str(R), "-c", "user.name=Raj117m", "-c", "user.email=Raj117m@users.noreply.github.com", *a], capture_output=True, text=True, encoding="utf-8")


SK = pathlib.Path.home() / ".claude/skills"; SEEN = R / "seen.local.txt"      # never published: it lists private folder names


def folders(): return {d.name for d in SK.iterdir() if (d / "SKILL.md").exists()} if SK.exists() else set()
def seen(): return set(SEEN.read_text(encoding="utf-8").split("\n")) if SEEN.exists() else set()


def main(a):
    if a and a[0] == "check":
        new = sorted(folders() - seen()); return print("Brain page is up to date" if not new else "NOT ON THE BRAIN PAGE YET: " + ", ".join(new) + " | add each with grow.py add, then grow.py seen FOLDER")
    if a and a[0] == "seen":
        if "--all" in a: sys.exit("no: add each one to the page first, that shortcut once hid 60 skills")      # 2026-12-26
        SEEN.write_text("\n".join(sorted(seen() | set(a[1:]))), encoding="utf-8"); return print("noted")
    if not a or a[0] not in ("add", "used", "area"): sys.exit(__doc__)
    git("pull", "-q", "--rebase"); t = json.loads(F.read_text(encoding="utf-8")); ids = {x["id"] for x in t["areas"]}; find = lambda n: next((i for i in t["items"] if i["n"].lower() == n.lower()), None)
    if a[0] == "used":
        it = find(a[1]) or sys.exit("no skill with that name"); it["used"] = True; msg = f"Used: {it['n']}"
    elif a[0] == "area":
        aid, name, line = a[1], a[2].strip(), a[3].strip().rstrip(".")
        if aid in ids or not aid.isalpha(): sys.exit("choose a new short id, letters only")
        if PRIVATE.search(name + " " + line) or len(name) > 18 or len(line) > 60: sys.exit("private, or too long (name 18, line 60)")
        t["areas"].append({"id": aid, "name": name, "line": line}); msg = f"New area {name}"; print("add its first skill now, so its neuron is not empty")
    else:
        area, name, line = a[1], a[2].strip(), a[3].strip()
        if area not in ids: sys.exit("areas: " + " ".join(sorted(ids)))
        if PRIVATE.search(name + " " + line): sys.exit("not added: that looks private")
        if len(name) > 26 or len(line) > 90: sys.exit("keep the name under 27 letters and the line under 91")
        if find(name): sys.exit("already in the tree")
        t["items"].append({"a": area, "n": name, "d": line, "on": dt.date.today().isoformat(), "used": "--used" in a}); msg = f"Add {name}"
    head = json.dumps({"areas": t["areas"]}, ensure_ascii=False, indent=1)[:-2]; F.write_text(head + ',\n "items": [\n' + ",\n".join("  " + json.dumps(i, ensure_ascii=False) for i in t["items"]) + "\n ]\n}\n", encoding="utf-8"); json.loads(F.read_text(encoding="utf-8"))
    git("add", "tree.json"); git("commit", "-q", "-m", msg + "\n\nCo-Authored-By: Claude Code <noreply@anthropic.com>"); r = git("push", "-q"); print(msg, "| live in about a minute" if not r.returncode else "| saved here, NOT published: " + r.stderr.strip()[-160:])


main(sys.argv[1:])
