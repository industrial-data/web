"""Create the Spanish project from the English .blend without modifying the source."""

import csv
import json
import sys
from pathlib import Path

import bpy

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from subtitulos import read_cues

ORIGINAL = HERE.parent / "Three Points.blend"
OUTPUT = HERE / "Tres puntos menos.blend"
BED = HERE.parents[2] / "three-points" / "soundtrack"
CAST = HERE.parents[1] / "reparto-es" / "reparto.json"
ROLES = ("E", "T", "M")
STEMS = (
    ("Música", "music.flac"),
    ("Planta y radio", "effects.flac"),
    ("Efectos de escena", "scene-effects.flac"),
    ("Espera • suspense", "wait.flac"),
)


def script(cut):
    with (HERE / cut / "guion.csv").open(encoding="utf-8", newline="") as stream:
        return list(csv.DictReader(stream))


def document(name, path):
    block = bpy.data.texts.new(name)
    block.write(path.read_text(encoding="utf-8"))
    block.use_fake_user = True


def add_tracks(scene, cut, cast, movie=False):
    rows = script(cut)
    editor = scene.sequence_editor_create()
    strips = editor.strips
    scene.sync_mode = "AUDIO_SYNC"
    scene["edition"] = "Doblaje es-ES • East Quay I"
    scene["editor"] = "Guion separado • pistas 1–3 voces, 4–7 música y efectos"
    scene.render.use_sequencer = movie
    scene.use_fake_user = True

    for channel, key in enumerate(ROLES, 1):
        person = cast[key]
        name = person["character"].split()[0]
        path = HERE / cut / f"{name.lower()}.flac"
        editor.channels[channel].name = name
        lines = [row for row in rows if row["ID"] == key]
        # The camera uses full stems. In the review scenes expose individual
        # takes of each stem, including the room tail up to the next take.
        for i, row in enumerate(lines if movie else [None]):
            label = f"{name} • {row['Toma']} • {row['Tratamiento']}" if row else name
            sound = strips.new_sound(label, str(path), channel, 1)
            assert sound.content_duration == scene.frame_end
            sound.show_waveform = True
            sound.sound["voice_id"] = person["voice_id"]
            sound.sound["personaje"] = person["character"]
            if row:
                first = int(float(row["Entrada (s)"]) * 24)
                last = int((float(row["Salida (s)"]) + 0.28) * 24) + 1
                if i + 1 < len(lines):
                    last = min(last, int(float(lines[i + 1]["Entrada (s)"]) * 24))
                sound.left_handle = first + 1
                sound.right_handle = last + 1
                sound["texto"] = row["Texto"]
                sound["toma"] = int(row["Toma"])
            sound.color_tag = ("COLOR_04", "COLOR_05", "COLOR_02")[channel - 1]

    for channel, (name, filename) in enumerate(STEMS, 4):
        editor.channels[channel].name = name
        audio = strips.new_sound(name, str(BED / cut / filename), channel, 1)
        assert audio.content_duration == scene.frame_end
        if not audio.sound.packed_file:
            audio.sound.pack()

    if movie:
        scene["editor"] += ", 8 imagen limpia, 9 subtítulos ES"
        editor.channels[8].name = "Imagen limpia"
        editor.channels[9].name = "Subtítulos ES"
        video = strips.new_movie(
            "Imagen sin subtítulos", str(HERE / cut / "imagen.mp4"), 8, 1
        )
        assert video.content_duration == scene.frame_end
        for i, (start, end, speaker, lines) in enumerate(read_cues(cut), 1):
            title = f"{i:03d} • {cast[speaker]['character']}"
            caption = strips.new_effect(title, "TEXT", 9, start + 1, length=end - start)
            caption.text = "\n".join(lines)
            caption.location = (0.5, 0.27 if cut == "short" else 0.0648)
            caption.font_size = 54 if cut == "short" else 40
            caption.use_box = cut == "short"
            caption.box_color = (0.012, 0.012, 0.016, 0.84)
        editor.channels[9].mute = False
        scene.frame_set(45 if cut == "widescreen" else 25)
    for strip in strips:
        strip.select = False


def editing_workspace():
    """Open on the finished film, with dialogue and text visible in the timeline."""
    area = max(bpy.context.screen.areas, key=lambda a: a.width * a.height)
    area.type = "SEQUENCE_EDITOR"
    space = area.spaces.active
    space.view_type = "SEQUENCER_PREVIEW"
    space.show_seconds = True
    space.show_region_channels = True
    space.use_zoom_to_fit = True
    bpy.context.workspace.name = "Doblaje ES"
    region = next(r for r in area.regions if r.type == "WINDOW")
    with bpy.context.temp_override(area=area, region=region):
        if bpy.ops.sequencer.view_all.poll():
            bpy.ops.sequencer.view_all()


def build():
    if Path(bpy.data.filepath).resolve() != ORIGINAL:
        raise RuntimeError(
            "Run from the original Three Points.blend in a fresh session"
        )
    cast = json.loads(CAST.read_text(encoding="utf-8"))["characters"]
    camera, wide, short = [
        bpy.data.scenes["Three Points • " + key]
        for key in ("East Quay", "Picture review", "Short review")
    ]
    for scene in (camera, wide, short):
        scene.sequence_editor_clear()
    for sound in list(bpy.data.sounds):
        if not sound.users:
            bpy.data.sounds.remove(sound)
    camera.name = "East Quay • Cámara 3D"
    wide.name = "Tres puntos menos • Película"
    short.name = "Tres puntos menos • Short"
    add_tracks(camera, "widescreen", cast)
    add_tracks(wide, "widescreen", cast, movie=True)
    add_tracks(short, "short", cast, movie=True)
    document("Reparto ES.json", CAST)
    document("Guion • Película.csv", HERE / "widescreen/guion.csv")
    document("Guion • Short.csv", HERE / "short/guion.csv")
    document("Subtítulos • Película.srt", HERE / "widescreen/subtitulos.es.srt")
    document("Subtítulos • Short.srt", HERE / "short/subtitulos.es.srt")
    bpy.context.window.scene = wide
    editing_workspace()
    for scene in (wide, short, camera):
        scene.render.filepath = "//work/es/" + scene.name + "/"
    bpy.ops.file.make_paths_relative()
    bpy.context.preferences.filepaths.save_version = 0
    bpy.ops.wm.save_as_mainfile(
        filepath=str(OUTPUT), compress=True, relative_remap=True
    )
    print(
        "Saved",
        OUTPUT.name,
        len(camera.objects),
        "objects",
        len(bpy.data.sounds),
        "sounds",
    )


if __name__ == "__main__":
    build()
