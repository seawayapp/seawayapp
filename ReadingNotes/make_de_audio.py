"""Make the German mp3 for every reading note that has a "de" text and no audio yet.

    python make_de_audio.py            make what is missing
    python make_de_audio.py --check    only report missing / unused files

Voice: de-DE-ConradNeural (needs: pip install edge-tts, and node to read the .js data files).
Files go to audio/de/<hash of the text>.mp3; de_audio.js works out the same name in the page.
"""
import asyncio, html, json, re, subprocess, sys
from pathlib import Path

VOICE = "de-DE-ConradNeural"
HERE = Path(__file__).resolve().parent
OUT = HERE / "audio" / "de"

READ_JS = r"""
const fs = require("fs"), out = [];
for (const f of fs.readdirSync("data").filter((f) => /^RN_.*\.js$/.test(f)))
  for (const p of new Function(fs.readFileSync("data/" + f, "utf8") + ";return mainData")().paragraph) out.push(p.de);
const w = {}; new Function("window", fs.readFileSync("7_Habits/7_habits_notes.js", "utf8"))(w);
for (const c of w.SEVEN_HABITS_NOTES.chapters) for (const n of c.notes) out.push(n.de);
const m = fs.readFileSync("Mindfulness_in_Plain_English.html", "utf8").match(/const BOOK = (\[[\s\S]*?\n      \]);/);
for (const c of new Function("return " + m[1])()) for (const n of c.notes) out.push(n.de);
process.stdout.write(JSON.stringify(out.filter(Boolean)));
"""


def plain(s):
    return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", "", re.sub(r"<br\s*/?>", " ", s, flags=re.I))).strip()


def fnv(data, h):
    for b in data:
        h = ((h ^ b) * 0x01000193) & 0xFFFFFFFF
    return f"{h:08x}"


def name(s):
    b = plain(s).encode("utf-8")
    return fnv(b, 0x811C9DC5) + fnv(b, 0x9747B28C) + ".mp3"


def spoken(s):
    """Each line becomes its own sentence, so the voice pauses between lines."""
    parts = [plain(p) for p in re.split(r"<br\s*/?>|\n", s, flags=re.I)]
    return html.unescape(" ".join(p if p[-1] in ".!?:;,…“–" else p + "." for p in parts if p))


async def make(s, sem):
    import edge_tts
    dest = OUT / name(s)
    async with sem:
        for attempt in range(4):
            tmp = dest.with_suffix(".part")
            try:
                await edge_tts.Communicate(spoken(s), VOICE).save(str(tmp))
                if tmp.stat().st_size < 2000:
                    raise RuntimeError("audio too short")
                tmp.replace(dest)
                return None
            except Exception as e:
                tmp.unlink(missing_ok=True)
                err = e
                await asyncio.sleep(2 * (attempt + 1))
        return f"{plain(s)[:60]}: {err}"


async def main():
    raw = subprocess.run(["node", "-e", READ_JS], cwd=HERE, capture_output=True, check=True).stdout
    texts = {name(s): s for s in json.loads(raw.decode("utf-8"))}
    OUT.mkdir(parents=True, exist_ok=True)
    have = {p.name for p in OUT.glob("*.mp3")}
    todo = [s for n, s in texts.items() if n not in have]
    print(f"{len(texts)} German texts, {len(todo)} without audio, {len(have - set(texts))} unused mp3")
    for n in sorted(have - set(texts)):
        print("  unused:", n)
    if "--check" in sys.argv or not todo:
        return 0
    sem = asyncio.Semaphore(12)
    errors = [e for e in await asyncio.gather(*(make(s, sem) for s in todo)) if e]
    print(f"made {len(todo) - len(errors)}")
    for e in errors:
        print("  failed:", e)
    return 1 if errors else 0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.exit(asyncio.run(main()))
