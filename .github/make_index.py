import subprocess
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import quote
from xml.sax.saxutils import quoteattr

USER, REPO, AUTHOR = "sivabenepoivediamo", "reaper-jsfx", "sivabenepoivediamo"
CATEGORIES = {
    "Block Chords.jsfx": "MIDI",
    "Harmony.jsfx": "MIDI",
    "Boss CE-1 Chorus Ensemble.jsfx": "Pedals",
    "Dallas Arbiter Rangemaster Treble Booster.jsfx": "Pedals",
    "Maestro FZ-1 Fuzz Tone.jsfx": "Pedals",
}
DEFAULT_CATEGORY = "Audio"


def git(*args):
    return subprocess.check_output(["git", *args], text=True).strip()


def desc_of(path):
    for line in path.read_text(encoding="utf-8", errors="ignore").splitlines():
        if line.startswith("desc:"):
            return line[5:].strip()
    return path.stem


packages = {}
for path in sorted(Path(".").glob("*.jsfx")):
    name = path.name
    count = git("rev-list", "--count", "HEAD", "--", name)
    sha, date, subject = git("log", "-1", "--format=%H%n%cI%n%s", "--", name).split("\n", 2)
    time = datetime.fromisoformat(date).astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    url = f"https://raw.githubusercontent.com/{USER}/{REPO}/{sha}/{quote(name)}"
    changelog = subject.replace("]]>", "]]]]><![CDATA[>")
    category = CATEGORIES.get(name, DEFAULT_CATEGORY)
    packages.setdefault(category, []).append(
        f'    <reapack name={quoteattr(name)} type="effect" desc={quoteattr(desc_of(path))}>\n'
        f'      <version name="1.{count}" author={quoteattr(AUTHOR)} time="{time}">\n'
        f'        <changelog><![CDATA[{changelog}]]></changelog>\n'
        f'        <source>{url}</source>\n'
        f'      </version>\n'
        f'    </reapack>\n'
    )

out = ['<?xml version="1.0" encoding="utf-8"?>\n', f'<index version="1" name={quoteattr(USER)}>\n']
for category, items in packages.items():
    out.append(f'  <category name={quoteattr(category)}>\n')
    out.extend(items)
    out.append('  </category>\n')
out.append(f'''  <metadata>
    <description><![CDATA[{{\\rtf1\\ansi
A collection of JSFX experiments for REAPER: MIDI chord and scale tools, and guitar pedal emulations.\\par
}}]]></description>
    <link rel="website" href="https://{USER}.github.io/{REPO}/">Website</link>
    <link rel="website" href="https://github.com/{USER}/{REPO}">GitHub</link>
  </metadata>
</index>
''')
Path("index.xml").write_text("".join(out), encoding="utf-8")
