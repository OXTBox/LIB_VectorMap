#!/usr/bin/env python3
"""make_vectormap.py - one session's work as a city table (LIB_VectorMap step 1).

    python3 -I tools/make_vectormap.py --day 2026-11-29        writes maps/2026-11-29.vmap, prints a summary
    python3 -I tools/make_vectormap.py --day 2026-11-29 --out -  the table on stdout instead
    python3 -I tools/make_vectormap.py --day 2026-11-29 --until 16:55   only the commits before 16:55

Standard library only. Reads, never writes, everything outside LIB_VectorMap/maps:
  git log --all of every repo under ~/projects (commits whose COMMITTER time, local clock, falls on the day)
  LIB_DEV/ProjectMap/board.txt            the system (zone) of each repo, its next: line
  LIB_DEV/PriorityTube/items.txt, extra_items.txt, claude_sizes.txt   Tube ids and titles
  LIB_SYSTEM/ISSUES/INDEX.md              which issues are still open
  the Tube's stamp (LIB_DEV/PriorityTube/tools/tube_stamp.py): the table's second line says which Tube it saw

THE TABLE (GAD style: plain text, one tab-separated line a building, "#" lines are comments)
  system     the Project Map zone of the repo: ENGINES, GAMES, BLOCKS, TOOLS, SYSTEM
  concept    the repo
  feature    the branch the commits were made on ("main" for commits straight on main/master),
             or "next" for the repo's next step on the Project Map (a planned lot, not built yet)
  kind       tower (ENGINES), arena (GAMES), library (BLOCKS), factory (TOOLS), toolshed (SYSTEM)
  footprint  files changed (different files over the feature's commits); 1 for a planned lot
  height     storeys: commits x 2 + log2(1 + lines changed), rounded; a big commit cannot flatten the rest
  glow       0.30..1.00: how late in the day the last commit was (1.00 = the day's last hour)
  colour     the Project Map's colours, by this rule:
               gold      a branch merged into main (done)
               green     commits straight on main (working, in main)
               hotpink   a branch NOT merged into main (waits for the owner's look)
               red       the feature's commits name an ISSUE that INDEX.md still lists as open
               white     the repo's next step (board next:), a planned lot
  beacons    Tube ids and ISSUE numbers named in the feature's commits, comma separated (empty: none)
  label      what the building shows: the feature name
  commits    the number of commits (merge commits not counted: they are the gold, not the work)
  lines      lines added + deleted
  last       the time of the feature's last commit, HH:MM
  note       the newest commit subject (or the next: line), shortened

Which branch a commit belongs to: each local side branch owns the commits from where it was created
(the oldest line of its reflog, "branch: Created from ...") to its tip; with no reflog, what main does not
have yet. When two branches hold a commit (one made from the other's tip) the one owning fewer commits wins.
Commits no side branch owns belong to "main" (or "master"). A branch that was fast-forwarded into main keeps
its name while the branch and its reflog are still there; a deleted branch's commits count as main's.
"""
import argparse
import math
import os
import re
import subprocess
import sys
from datetime import datetime, timedelta

PROJECTS = os.path.expanduser("~/projects")
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# repo folder -> name on the Project Map board, where they differ
BOARD_ALIAS = {"xt3D_Raylib_Livecode_Bridge": "xt3d"}
# repos the board does not list yet: their zone
ZONE_FALLBACK = {"LIB_SCREENS": "BLOCKS", "LIB_AUDIO": "BLOCKS", "LIB_CONFIG": "BLOCKS"}
KIND = {"ENGINES": "tower", "GAMES": "arena", "BLOCKS": "library", "TOOLS": "factory", "SYSTEM": "toolshed"}
MAIN_NAMES = ("main", "master")
MERGES = [0]  # merge commits seen (the summary counts them)
COLUMNS = ["system", "concept", "feature", "kind", "footprint", "height", "glow", "colour",
           "beacons", "label", "commits", "lines", "last", "note"]


def git(repo, *args):
    r = subprocess.run(["git", "-C", repo] + list(args), capture_output=True, text=True)
    return r.stdout if r.returncode == 0 else ""


# the maps are public: words the public rules keep out of public files are put plainly (owner's rules: no engine
# version names, no genre word for his games, no private names)
PUBLIC_WORDS = [(r"LiveCode 9\.6\.3", "the old engine"), (r"\b9\.6\.3\b", "old engine"),
                (r"\bshooters\b", "attackers"), (r"\bshooter\b", "attacker"), (r"\bBILL/", "the owner's folder/")]


def public(text):
    for pat, plain in PUBLIC_WORDS:
        text = re.sub(pat, plain, text, flags=re.I)
    return text


def clean(text, n=90):
    text = public(re.sub(r"[\t\r\n]+", " ", text).strip())
    return text if len(text) <= n else text[: n - 3].rstrip() + "..."


def read_board():
    """board name -> {"zone": .., "next": [..]}"""
    board = {}
    cur = None
    path = os.path.join(PROJECTS, "LIB_DEV/ProjectMap/board.txt")
    try:
        lines = open(path, encoding="utf-8", errors="replace").read().splitlines()
    except OSError:
        return board
    for line in lines:
        if line.startswith("== "):
            parts = [p.strip() for p in line[3:].split("|")]
            cur = parts[0]
            board[cur] = {"zone": parts[1] if len(parts) > 1 else "", "next": []}
        elif cur and line.startswith("next:"):
            board[cur]["next"].append(line[5:].strip())
    return board


def read_tube():
    """Tube id -> title; repo -> the Tube id of its "next step of <repo>" bubble"""
    titles, next_of = {}, {}
    tube = os.path.join(PROJECTS, "LIB_DEV/PriorityTube")
    for name in ("items.txt", "extra_items.txt"):
        try:
            rows = open(os.path.join(tube, name), encoding="utf-8", errors="replace").read().splitlines()
        except OSError:
            continue
        for row in rows:
            if not row or row.startswith("#"):
                continue
            f = row.split("\t")
            if len(f) < 3:
                continue
            if name == "items.txt":
                titles[f[0]] = f[5] if len(f) > 5 else f[1]
                m = re.match(r"next step of (\S+)", f[1])
                if m:
                    next_of[m.group(1)] = f[0]
            else:
                titles[f[0]] = f[3] if len(f) > 3 else f[2]
    try:
        for row in open(os.path.join(tube, "claude_sizes.txt"), encoding="utf-8", errors="replace"):
            f = row.rstrip("\n").split("\t")
            if row.startswith("#") or len(f) < 4:
                continue
            titles.setdefault(f[0], f[3])
    except OSError:
        pass
    return titles, next_of


def read_open_issues():
    opened = set()
    try:
        text = open(os.path.join(PROJECTS, "LIB_SYSTEM/ISSUES/INDEX.md"), encoding="utf-8").read()
    except OSError:
        return opened
    for m in re.finditer(r"^\| \[(\d{4})\][^|]*\| ([^|]+)\|", text, re.M):
        status = m.group(2).strip().lower()
        if status.startswith(("open", "bugged", "parked")):
            opened.add(m.group(1))
    return opened


def day_span(day, until=None):
    """the day as (start, end) datetimes; end = HH:MM until, if given"""
    start = datetime.strptime(day, "%Y-%m-%d")
    end = start + timedelta(days=1)
    if until:
        end = datetime.strptime(day + " " + until, "%Y-%m-%d %H:%M")
    return start, end


def day_commits(repo, day, until=None):
    """commits whose committer time (local clock) falls on the day (before HH:MM until, if given): dicts, newest first"""
    return span_commits(repo, *day_span(day, until))


def span_commits(repo, start, end):
    """commits whose committer time (local clock) is in start <= t < end: dicts, newest first"""
    since = (start - timedelta(days=1)).strftime("%Y-%m-%d")
    out = git(repo, "log", "--all", "--since=" + since, "--format=%x1e%H%x1f%P%x1f%ct%x1f%s", "--numstat")
    commits = []
    for block in out.split("\x1e")[1:]:
        head, _, stat = block.partition("\n")
        h, parents, ct, subject = head.split("\x1f", 3)
        t = datetime.fromtimestamp(int(ct))
        if not (start <= t < end):
            continue
        files, lines = set(), 0
        for row in stat.splitlines():
            f = row.split("\t")
            if len(f) == 3:
                files.add(f[2])
                if f[0].isdigit():
                    lines += int(f[0])
                if f[1].isdigit():
                    lines += int(f[1])
        commits.append({"hash": h, "parents": parents.split(), "time": t, "subject": subject,
                        "files": files, "lines": lines})
    return commits


def own_commits(repo, branch, main):
    """the commits made on a branch: from where it was created (its reflog's oldest line,
    "branch: Created from ...") to its tip; with no reflog, what main does not have yet"""
    log = git(repo, "reflog", "show", "--format=%H %gs", branch).strip().splitlines()
    fork = None
    if log and " branch: Created from" in log[-1]:
        fork = log[-1].split()[0]
    span = (fork + ".." + branch) if fork else (main + ".." + branch)
    return set(git(repo, "rev-list", span).split())


MERGE_NAME = re.compile(r"^(?:Merge|Try-out:)\s+(?:branch\s+)?'?([A-Za-z0-9._/-]+)'?")
MERGE_PAREN = re.compile(r"\(([A-Za-z0-9._/]+-[A-Za-z0-9._/-]+)\)")
MERGE_CACHE = {}
MERGE_AT = {}   # repo -> {branch name: the merge commit that brought it in}


def merge_owners(repo):
    """commit hash -> branch name, read from the merge commits: a merge's second side (what its first parent
    lacked) is the branch it brought in, named by its message ("Merge game-notes ...", "Merge branch 'x'").
    The oldest merge that brought a commit in names it. Merges of main into a branch name nothing.
    This gives back the names of branches deleted after their merge (fast-forwarded ones stay lost)."""
    if repo in MERGE_CACHE:
        return MERGE_CACHE[repo]
    owners = {}
    out = git(repo, "log", "--all", "--merges", "--reverse", "--format=%H %P%x1f%s")
    for row in out.splitlines():
        head, _, subject = row.partition("\x1f")
        parts = head.split()
        if len(parts) < 3:
            continue
        m = MERGE_NAME.match(subject)
        if not m or m.group(1) in MAIN_NAMES or m.group(1) in ("into", "remote-tracking"):
            continue
        name = m.group(1)
        if "-" not in name:  # "Merge round 13 (bridge-calls-13): ..." names the branch in brackets
            p = MERGE_PAREN.search(subject)
            if p:
                name = p.group(1)
        MERGE_AT.setdefault(repo, {}).setdefault(name, parts[0])
        for h in git(repo, "rev-list", parts[2], "^" + parts[1]).split():
            owners.setdefault(h, name)
    MERGE_CACHE[repo] = owners
    return owners


def branch_of(repo, commits):
    """commit hash -> branch name: the side branch the commit was made on (see own_commits),
    the newest such branch when two hold it (a branch made from another's tip), else the main name"""
    refs = git(repo, "for-each-ref", "--format=%(refname:short) %(objectname) %(creatordate:unix)",
               "refs/heads").split("\n")
    tips = [r.split() for r in refs if r.strip()]
    main = next((t[0] for t in tips if t[0] in MAIN_NAMES), "main")
    main_tip = next((t[1] for t in tips if t[0] == main), "")
    side = [(t[0], own_commits(repo, t[0], main)) for t in tips
            if t[0] not in MAIN_NAMES and t[1] != main_tip]
    from_merges = merge_owners(repo)
    owner = {}
    for c in commits:
        holders = [(len(own), name) for name, own in side if c["hash"] in own]
        owner[c["hash"]] = min(holders)[1] if holders else from_merges.get(c["hash"], main)
    return owner, main


def merged(repo, branch, main):
    if not git(repo, "rev-parse", "--verify", "--quiet", "refs/heads/" + branch).strip():
        # known only from a merge commit (the branch was deleted): merged if that merge reached main
        at = MERGE_AT.get(repo, {}).get(branch)
        if not at:
            return False
        return subprocess.run(["git", "-C", repo, "merge-base", "--is-ancestor", at, main]).returncode == 0
    return subprocess.run(["git", "-C", repo, "merge-base", "--is-ancestor", branch, main]).returncode == 0


def build(day, until=None):
    """one calendar day's table (before HH:MM until, if given)"""
    return build_span(*day_span(day, until))


def build_span(day_start, day_end, with_next=True):
    """the table of every commit in day_start <= t < day_end (a day, or a working session); with_next: add the
    board's "next" lots (today's board: right for today only, so frozen past sessions leave them out)"""
    board = read_board()
    titles, next_of = read_tube()
    open_issues = read_open_issues()
    rows = []
    length = max(3600.0, (day_end - day_start).total_seconds())
    for name in sorted(os.listdir(PROJECTS), key=str.lower):
        repo = os.path.join(PROJECTS, name)
        if not os.path.isdir(os.path.join(repo, ".git")):
            continue
        commits = span_commits(repo, day_start, day_end)
        if not commits:
            continue
        bname = BOARD_ALIAS.get(name, name)
        zone = (board.get(bname) or {}).get("zone") or ZONE_FALLBACK.get(name, "BLOCKS")
        if zone not in KIND:
            zone = "SYSTEM"
        owner, main = branch_of(repo, commits)
        features = {}
        for c in commits:
            if len(c["parents"]) > 1:
                MERGES[0] += 1
                continue  # a merge: shows as gold on the branch it brought in
            features.setdefault(owner[c["hash"]], []).append(c)
        for feat, cs in features.items():
            files = set().union(*(c["files"] for c in cs))
            lines = sum(c["lines"] for c in cs)
            last = max(c["time"] for c in cs)
            text = " ".join(c["subject"] for c in cs)
            tube_ids = sorted(set(i for i in re.findall(r"\b([a-z]\d-\d\d|n-[0-9a-f]{8})\b", text) if i in titles))
            issues = sorted(set(re.findall(r"ISSUES? (\d{4})", text)))
            if feat == main:
                colour = "green"
            elif merged(repo, feat, main):
                colour = "gold"
            else:
                colour = "hotpink"
            if any(i in open_issues for i in issues):
                colour = "red"
            newest = max(cs, key=lambda c: c["time"])
            rows.append({
                "system": zone, "concept": name, "feature": feat, "kind": KIND[zone],
                "footprint": max(1, len(files)),
                "height": max(1, round(len(cs) * 2 + math.log2(1 + lines))),
                "glow": "%.2f" % (0.30 + 0.70 * min(1.0, (last - day_start).total_seconds() / length)),
                "colour": colour, "beacons": ",".join(tube_ids + ["ISSUE" + i for i in issues]),
                "label": feat, "commits": len(cs), "lines": lines, "last": last.strftime("%H:%M"),
                "note": clean(newest["subject"]),
            })
        nxt = (board.get(bname) or {}).get("next") or []
        if nxt and with_next:
            rows.append({
                "system": zone, "concept": name, "feature": "next", "kind": KIND[zone],
                "footprint": 1, "height": 1, "glow": "0.30", "colour": "white",
                "beacons": next_of.get(name, ""), "label": "next", "commits": 0, "lines": 0, "last": "",
                "note": clean(nxt[0]),
            })
    return rows


SESSION_GAP_HOURS = 3   # a quiet spell this long (no commit in any repo) ends a working session (owner 11 Dec: sessions)


def repos():
    return [os.path.join(PROJECTS, n) for n in sorted(os.listdir(PROJECTS), key=str.lower)
            if os.path.isdir(os.path.join(PROJECTS, n, ".git"))]


def find_sessions(gap_hours=SESSION_GAP_HOURS):
    """the working sessions: every commit of every repo in time order, cut where no commit came for gap_hours.
    A list of dicts: id (start as YYYY-MM-DD_HHMM), start, end (one second after the last commit), commits"""
    times = sorted(int(t) for repo in repos() for t in git(repo, "log", "--all", "--format=%ct").split())
    out, first, prev, n = [], None, None, 0
    for t in times + [None]:
        if t is not None and prev is not None and t - prev <= gap_hours * 3600:
            prev, n = t, n + 1
            continue
        if first is not None:
            start = datetime.fromtimestamp(first)
            out.append({"id": start.strftime("%Y-%m-%d_%H%M"), "start": start,
                        "end": datetime.fromtimestamp(prev + 1), "commits": n})
        first, prev, n = t, t, 1
    return out


def session_path(sid):
    return os.path.join(HERE, "maps", "sessions", sid + ".vmap")


def write_session_index(sessions):
    """maps/sessions/INDEX.txt: one line a session, frozen or not"""
    rows = ["# VectorMap working sessions (a quiet spell of %d hours or more ends one), made %s"
            % (SESSION_GAP_HOURS, datetime.now().strftime("%Y-%m-%d %H:%M")),
            "# id\tstart\tend\tcommits\tbuildings\trepos\tfrozen"]
    for se in sessions:
        path = session_path(se["id"])
        b = r = 0
        if os.path.exists(path):
            lines = [l.split("\t") for l in open(path, encoding="utf-8").read().splitlines() if l and not l.startswith("#")]
            built = [l for l in lines if len(l) > 2 and l[2] != "next"]
            b, r = len(built), len(set(l[1] for l in built))
        rows.append("\t".join([se["id"], se["start"].strftime("%Y-%m-%d %H:%M"), se["end"].strftime("%Y-%m-%d %H:%M"),
                               str(se["commits"]), str(b), str(r), "yes" if os.path.exists(path) else "no"]))
    with open(os.path.join(HERE, "maps", "sessions", "INDEX.txt"), "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(rows) + "\n")


def tube_stamp_words():
    """the Priority Tube's stamp when this table was made ("rev 43 · 3f9c2d1a"), from LIB_DEV's tube_stamp.py"""
    sys.path.insert(0, os.path.join(PROJECTS, "LIB_DEV/PriorityTube/tools"))
    try:
        import tube_stamp
        return tube_stamp.order_stamp() or "no stamp yet"
    except ImportError:
        return "unknown"


def table_text(day, rows):
    out = ["# VectorMap table, %s, made %s by LIB_VectorMap/tools/make_vectormap.py (columns: see its header)"
           % (day if " " in day else "day " + day, datetime.now().strftime("%Y-%m-%d %H:%M")),
           "# made with the Priority Tube at " + tube_stamp_words(),
           "# " + "\t".join(COLUMNS)]
    for r in rows:
        out.append("\t".join(clean(str(r[c]), 200) for c in COLUMNS))
    return "\n".join(out) + "\n"


def summary(day, rows):
    built = [r for r in rows if r["feature"] != "next"]
    repos = sorted(set(r["concept"] for r in built))
    n = sum(r["commits"] for r in built)
    say = ["%s: %d commits + %d merges in %d repos, %d buildings + %d planned lots."
           % (day, n, MERGES[0], len(repos), len(built), len(rows) - len(built))]
    for repo in repos:
        rs = [r for r in built if r["concept"] == repo]
        say.append("  %-28s %s" % (repo, ", ".join("%s (%d, %s)" % (r["feature"], r["commits"], r["colour"]) for r in rs)))
    say.append("Tallest:")
    for r in sorted(built, key=lambda r: -r["height"])[:5]:
        say.append("  %3d storeys  %s / %s  (%d commit(s), %d lines)" % (r["height"], r["concept"], r["feature"], r["commits"], r["lines"]))
    red = [r for r in built if r["colour"] == "red"]
    pink = [r for r in built if r["colour"] == "hotpink"]
    say.append("Open issues touched: " + (", ".join("%s / %s (%s)" % (r["concept"], r["feature"], r["beacons"]) for r in red) or "none"))
    say.append("Waiting for a look (branch not merged): " + (", ".join("%s / %s" % (r["concept"], r["feature"]) for r in pink) or "none"))
    return "\n".join(say)


def main():
    ap = argparse.ArgumentParser(description="one session's work as a VectorMap city table")
    ap.add_argument("--day", default=datetime.now().strftime("%Y-%m-%d"), help="YYYY-MM-DD (default today)")
    ap.add_argument("--until", help="HH:MM: only commits before this time of the day (a session's end)")
    ap.add_argument("--out", help="file to write (default maps/<day>.vmap); - = stdout")
    ap.add_argument("--sessions", action="store_true", help="list the working sessions (and rewrite maps/sessions/INDEX.txt)")
    ap.add_argument("--session", help="one working session by its id (YYYY-MM-DD_HHMM, see --sessions)")
    ap.add_argument("--all-sessions", action="store_true",
                    help="freeze every finished session not frozen yet as maps/sessions/<id>.vmap")
    ap.add_argument("--force", action="store_true", help="with --session / --all-sessions: rewrite frozen ones, "
                    "and include the session still running (its last commit less than the gap ago)")
    a = ap.parse_args()
    if a.sessions or a.session or a.all_sessions:
        return sessions_main(a)
    rows = build(a.day, a.until)
    text = table_text(a.day, rows)
    if a.out == "-":
        sys.stdout.write(text)
        return
    path = a.out or os.path.join(HERE, "maps", a.day + ".vmap")
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)
    print("wrote", os.path.relpath(path, PROJECTS))
    print(summary(a.day, rows))


def sessions_main(a):
    sessions = find_sessions()
    os.makedirs(os.path.join(HERE, "maps", "sessions"), exist_ok=True)
    running = datetime.now() - sessions[-1]["end"] < timedelta(hours=SESSION_GAP_HOURS) if sessions else False
    if a.sessions:
        for se in sessions:
            print("%s  %s - %s  %4d commits%s" % (se["id"], se["start"].strftime("%d %b %H:%M"),
                  se["end"].strftime("%d %b %H:%M"), se["commits"], "  (running)" if running and se is sessions[-1] else ""))
        print(len(sessions), "sessions")
    pick = sessions if a.all_sessions else [se for se in sessions if se["id"] == a.session] if a.session else []
    if a.session and not pick:
        sys.exit("no session " + a.session + " (see --sessions)")
    for se in pick:
        path = session_path(se["id"])
        if os.path.exists(path) and not a.force:
            continue
        if running and se is sessions[-1] and not a.force:
            print("skipped", se["id"], "(still running: freeze it after a quiet spell, or --force)")
            continue
        MERGES[0] = 0
        rows = build_span(se["start"], se["end"], with_next=False)
        label = "session %s (%s - %s)" % (se["id"], se["start"].strftime("%Y-%m-%d %H:%M"), se["end"].strftime("%Y-%m-%d %H:%M"))
        text = table_text(label, rows)
        if a.out == "-":
            sys.stdout.write(text)
            continue
        with open(path, "w", encoding="utf-8", newline="\n") as f:
            f.write(text)
        built = [r for r in rows if r["feature"] != "next"]
        print("froze %s  %d buildings in %d repos" % (os.path.relpath(path, PROJECTS), len(built),
                                                     len(set(r["concept"] for r in built))))
    if a.out != "-":
        write_session_index(sessions)


if __name__ == "__main__":
    main()
