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
videos = json.loads((HOME.parent/"scripts/i18n/youtube.json").read_text())
for lang in languages:
    catalog["profiles"][lang] = (HOME / "channel" / f"description.{lang}.txt").read_text().strip()
releases = {**CUTS, "05-ten-high-short": 128, "06-the-fourth-point-short": 139}
parents = {cut[3:]: cut for cut in CUTS}
for i, (folder, duration) in enumerate(releases.items()):
    portrait = folder.endswith("-short")
    original = folder if folder in CUTS else parents[folder[3:].removesuffix("-short")]
    thumb = f"thumbnails/{folder}.jpg"
    assert (HOME / thumb).is_file(), thumb
    for lang in languages:
        stem = f"{folder[3:]}.{lang}"
        path = f"films/{folder}/{stem}"
        title, description = (HOME / (path + ".txt")).read_text().strip().split("\n\n", 1)
        count = len((HOME / (path + ".srt")).read_text().strip().split("\n\n"))
        # A sequel Short inherits its localized name and research URL from its film.
        item = entries[original, "en" if lang == "de" and folder in CUTS else lang].copy()
        if lang == "de" and folder in CUTS:
            item["name"] = "Drei Prozentpunkte" if folder.startswith("04") else title.split(" | ")[0]
        item["canon"] = "https://industrialdata.org/" + (lang+"/" if lang!="en" else "") + "films/" + folder[3:].removesuffix("-short") + "/"
        item["youtube"] = videos.get(lang,{}).get(folder[3:], "")
        image = thumb if lang=="en" else f"thumbnails/{lang}/{folder}.jpg"
        media = f"media/upload/{folder}.mp4" if lang=="en" else f"media/localized/{lang}/{folder}.{lang}.mp4"
        assert (HOME/image).is_file()
        item.update(i=i, folder=folder, duration=duration, length=f"{duration//60:02}:{duration%60:02}",
                    lang=lang, language=catalog["langs"][lang], stem=stem, thumb=image,
                    lead=description.split("\n\n")[0],
                    title=title, description=description, cues=count,
                    text=path+".txt", srt=path+".srt", video=media,
                    size="1080x1920" if portrait else "1920x1080",
                    audio="" if lang=="en" else f"media/{folder}/{stem}.m4a")
        entries[folder, lang] = item
        catalog["films"].append(item)
page.write_text(before + "const data=" + json.dumps(catalog,ensure_ascii=False,separators=(',',':')) + ";\n" + after)
