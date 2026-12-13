"""Refresh the copy-and-download dashboard from the release files."""
import json
from pathlib import Path
from prepare import CUTS, HOME

page=HOME/"Start here.html"
before,rest=page.read_text().split("const data=",1)
data,after=rest.split("\n",1)
catalog=json.loads(data.rstrip(";"))
for i,item in enumerate(catalog["films"]):
    folder=list(CUTS)[i//8]
    lang=item["lang"]
    stem=folder[3:]
    assert (HOME/item["text"]).parent.name==folder
    title,description=(HOME/item["text"]).read_text().strip().split("\n\n",1)
    count=len((HOME/item["srt"]).read_text().strip().split("\n\n"))
    item.update(title=title,description=description,cues=count,
                video=f"media/upload/{folder}.mp4",size="1080x1920" if folder.startswith("04") else "1920x1080",
                audio="" if lang=="en" else f"media/{folder}/{stem}.{lang}.m4a")
    for key in ("source","sub"):
        item.pop(key,None)
page.write_text(before+"const data="+json.dumps(catalog,ensure_ascii=False,separators=(',',':'))+";\n"+after)
