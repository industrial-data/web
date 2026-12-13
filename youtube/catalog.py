"""Refresh the copy-and-download dashboard from the release files."""
import json
from prepare import CUTS, HOME, LANGS

page = HOME / "Start here.html"
before, rest = page.read_text().split("const data=", 1)
data, after = rest.split("\n", 1)
catalog = json.loads(data.rstrip(";"))
catalog["langs"]["de"] = "Deutsch"
languages = ["en", *LANGS]
assert set(catalog["langs"]) == set(languages)
entries = {(row["folder"], row["lang"]): row for row in catalog["films"]}
catalog["films"] = []
for lang in languages:
    catalog["profiles"][lang] = (HOME / "channel" / f"description.{lang}.txt").read_text().strip()
for folder in CUTS:
    for lang in languages:
        stem = f"{folder[3:]}.{lang}"
        path = f"films/{folder}/{stem}"
        title, description = (HOME / (path + ".txt")).read_text().strip().split("\n\n", 1)
        count = len((HOME / (path + ".srt")).read_text().strip().split("\n\n"))
        # German is a YouTube language. Use the English cover and research page.
        item = entries[folder, "en" if lang == "de" else lang].copy()
        if lang == "de":
            item["name"] = "Drei Prozentpunkte" if folder.startswith("04") else title.split(" | ")[0]
            item["lead"] = description.split("\n\n")[0]
        item.update(lang=lang, language=catalog["langs"][lang], stem=stem,
                    title=title, description=description, cues=count,
                    text=path+".txt", srt=path+".srt", video=f"media/upload/{folder}.mp4",
                    size="1080x1920" if folder.startswith("04") else "1920x1080",
                    audio="" if lang=="en" else f"media/{folder}/{stem}.m4a")
        catalog["films"].append(item)
page.write_text(before + "const data=" + json.dumps(catalog,ensure_ascii=False,separators=(',',':')) + ";\n" + after)
