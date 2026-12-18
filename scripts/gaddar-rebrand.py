#!/usr/bin/env python3
"""Re-applies the Gaddar brand to the tree after upstream changes are merged.

Run from the repository root (no arguments). Idempotent: on a tree that is
already Gaddar it changes nothing. Keeps the MIT copyright line as it is.

  - moves any file still under java/me/codeshare/shroudly to java/com/gaddar/app
  - renames files whose names carry the old brand
  - rewrites the old brand in android/, core/, locales/ and package.json
    (package name, Kotlin package, strings, comments, locale JSON, C sources)
  - never touches LICENSE, third_party/ or the old brand's own hosts
    (those are blank in Endpoints.kt and must stay so)
"""
import json, os, re, shutil, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)
SCAN_DIRS = ["android", "core", "locales"]
SKIP_DIRS = {"build", ".gradle", "third_party", "smoke-out", "node_modules", ".cxx"}
TEXT_EXT = {".kt", ".kts", ".java", ".xml", ".json", ".txt", ".md", ".c", ".h", ".cc", ".cpp", ".js", ".sh", ".py",
            ".gradle", ".pro", ".properties", ".yml", ".yaml", ".toml", ".cmake", ".in", ".html", ".css", ".svg"}
KEEP_LINE = "Copyright (c) 2026 Codeshare Technology Ltd"

# Order matters: longer / more specific first.
RULES = [
    ("me.codeshare.shroudly", "com.gaddar.app"),
    ("me/codeshare/shroudly", "com/gaddar/app"),
    ("'me', 'codeshare', 'shroudly'", "'com', 'gaddar', 'app'"),
    ("https://codeshare.me/projects/shroudly/privacy", ""),
    ("shroudly.codeshare.me", "gaddar.example.org"),
    ("github.com/umutxyp/Shroudly", "github.com"),
    ("umutxyp/Shroudly", "Gaddar"),
    ("/api/shroudly/report", ""),
    ("SHROUDLY_", "GADDAR_"),
    ("ShroudlyVpnService", "ShroudlyVpnService"),   # class names stay (file names too): no user-visible text
    ("Shroudly's", "Gaddar's"),
    ("SHROUDLY", "GADDAR"),
    ("Shroudly", "Gaddar"),
    ("shroudly", "gaddar"),
    ("A Codeshare product", "A Gaddar product"),
    ("Codeshare's", "the project's"),
    ("codeshare.me", "gaddar.example.org"),
    ("Codeshare", "Gaddar"),
    ("codeshare", "gaddar"),
    ("umutxyp", "gaddar"),
]
# Identifiers that must keep their spelling so the build still links.
PROTECT = ["ShroudlyVpnService", "ShroudlyProxyService", "shroudlycore_jni", "libshroudlycore", "ShroudlyTileService",
           "ShroudlyApp", "shroudly_core", "ShroudlyVpn", "ShroudlyProxy"]

def rewrite(text):
    if not re.search(r"shroudly|codeshare|umutxyp", text, re.I):
        return text
    lines = text.split("\n")
    out = []
    for line in lines:
        if KEEP_LINE in line:
            out.append(line); continue
        marks = {}
        for i, p in enumerate(PROTECT):
            tok = "\x00%d\x00" % i
            if p in line:
                line = line.replace(p, tok); marks[tok] = p
        for a, b in RULES:
            if a in line:
                line = line.replace(a, b)
        for tok, p in marks.items():
            line = line.replace(tok, p)
        out.append(line)
    return "\n".join(out)

def walk():
    for d in SCAN_DIRS:
        for dp, dns, fns in os.walk(d):
            dns[:] = [x for x in dns if x not in SKIP_DIRS]
            for f in fns:
                yield os.path.join(dp, f)

moved = changed = 0
# 1. files under the old package
for src_root in ["android/app/src/main/java", "android/app/src/test/java", "android/app/src/androidTest/java"]:
    old = os.path.join(src_root, "me/codeshare/shroudly")
    new = os.path.join(src_root, "com/gaddar/app")
    if os.path.isdir(old):
        for dp, _, fns in os.walk(old):
            for f in fns:
                s = os.path.join(dp, f); rel = os.path.relpath(s, old); t = os.path.join(new, rel)
                os.makedirs(os.path.dirname(t), exist_ok=True); shutil.move(s, t); moved += 1
        shutil.rmtree(os.path.join(src_root, "me"), ignore_errors=True)
# 2. file names
for p in list(walk()):
    base = os.path.basename(p)
    if re.search(r"shroudly|codeshare", base, re.I) and not any(k in base for k in PROTECT):
        nb = re.sub("shroudly", "gaddar", re.sub("Shroudly", "Gaddar", base)); nb = nb.replace("codeshare", "gaddar").replace("Codeshare", "Gaddar")
        shutil.move(p, os.path.join(os.path.dirname(p), nb)); moved += 1
# 3. contents
for p in list(walk()) + ["package.json"]:
    if os.path.splitext(p)[1] not in TEXT_EXT and os.path.basename(p) not in ("notices.txt", ".shroudly-pin", ".gaddar-pin"):
        continue
    try:
        s = open(p, encoding="utf-8").read()
    except (UnicodeDecodeError, FileNotFoundError):
        continue
    n = rewrite(s)
    if p.endswith(".json"):
        try: json.loads(n)
        except ValueError: print("JSON broken after rewrite, left as is:", p); continue
    if n != s:
        open(p, "w", encoding="utf-8").write(n); changed += 1
pin = "android/.shroudly-pin"
if os.path.exists(pin): shutil.move(pin, "android/.gaddar-pin"); moved += 1
# 3b. Gaddar's own files win over whatever upstream brought: the Follow screen
#     (Telegram channel), Branding.kt, components/follow.json, and every logo
#     asset (branding/make-assets.py draws them all from branding/logo-master.png).
overlay = os.path.join("branding", "overlay")
for dp, _, fs in os.walk(overlay):
    for f in fs:
        src = os.path.join(dp, f); dst = os.path.relpath(src, overlay)
        os.makedirs(os.path.dirname(dst) or ".", exist_ok=True)
        if not os.path.exists(dst) or open(src, "rb").read() != open(dst, "rb").read():
            shutil.copyfile(src, dst); changed += 1
ip = os.path.join("components", "InfoPanel.js")
if os.path.exists(ip):
    t = open(ip, encoding="utf-8").read()
    t2 = "\n".join(l for l in t.split("\n") if "FOLLOW.codeshare" not in l and "FOLLOW.gaddar" not in l)
    if t2 != t: open(ip, "w", encoding="utf-8").write(t2); changed += 1
ch = os.path.join("android", "app", "src", "main", "java", "com", "gaddar", "app", "Chrome.kt")
if os.path.exists(ch):
    t = open(ch, encoding="utf-8").read()
    t2 = t.replace("Tab.values().filter { it != Tab.LOGS && it != Tab.FOLLOW }", "Tab.values().filter { it != Tab.LOGS }")
    if t2 != t: open(ch, "w", encoding="utf-8").write(t2); changed += 1
# 3c. Gaddar's own strings (Follow screen) in every locale; other languages
#     fall back to English until translated.
ov = json.load(open(os.path.join("branding", "overlay-strings.json"), encoding="utf-8"))
for f in sorted(os.listdir("locales")):
    if not f.endswith(".json"): continue
    lp = os.path.join("locales", f); code = f[:-5]
    d = json.load(open(lp, encoding="utf-8"))
    want = dict(ov["en"]); want.update(ov.get(code, {}))
    if any(d.get(k) != v for k, v in want.items()):
        d.update(want)
        open(lp, "w", encoding="utf-8").write(json.dumps(d, ensure_ascii=False, indent=2) + "\n"); changed += 1
import subprocess
subprocess.run([sys.executable, os.path.join("branding", "make-assets.py")], check=True)
print(f"rebrand: {moved} files moved/renamed, {changed} files rewritten")
# 4. nothing left
left = []
for p in walk():
    if os.path.splitext(p)[1] not in TEXT_EXT: continue
    try: s = open(p, encoding="utf-8").read()
    except (UnicodeDecodeError, FileNotFoundError): continue
    for i, line in enumerate(s.split("\n"), 1):
        if KEEP_LINE in line: continue
        if re.search(r"shroudly|codeshare|umutxyp", line, re.I) and not any(k in line for k in PROTECT):
            left.append(f"{p}:{i}")
if left:
    print("old brand still present:\n  " + "\n  ".join(left[:50])); sys.exit(1)
print("rebrand: clean")
