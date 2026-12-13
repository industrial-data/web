"""Link the five external FLAC tracks to the locked Blender timeline."""

from soundtrack import FILM, STEMS, TRACKS


def add_soundtrack(scene):
    strips = scene.sequence_editor_create().strips
    assert not len(strips)
    for channel, (label, filename) in enumerate(TRACKS, 1):
        strip = strips.new_sound(label, str(STEMS / filename), channel, 1)
        assert strip.frame_duration == scene.frame_end == 9408
        strip.sound.filepath = "//soundtrack/" + filename
    scene.sync_mode = "AUDIO_SYNC"
    # The grade, charts and captions live in the finished MP4. Only use its
    # picture for review, sharing the same five sound datablocks as the camera.
    if FILM.is_file():
        review = scene.copy()
        review.name = "The Fourth Point • Picture review"
        review.use_fake_user = True
        review.camera = None
        for collection in list(review.collection.children):
            review.collection.children.unlink(collection)
        review.render.resolution_y = 1080
        review.render.use_sequencer = True
        review.render.filepath = "//work/review/view-"
        review.view_settings.view_transform = "Standard"
        review.view_settings.look = "None"
        video = review.sequence_editor.strips.new_movie("Finished picture", str(FILM), 6, 1)
        assert video.frame_duration == scene.frame_end
        video.filepath = "//" + FILM.name


def cut_scene(scene):
    """Assemble all cuts on channels six and seven without baking the new sets."""
    from plan import HERE, STOCK, TIMELINE, span
    import json

    trims = json.load(open(HERE / "assets/reel.json"))
    movie = HERE / "assets/East Quay selects.mp4"
    cut = scene.copy()
    cut.name = "The Fourth Point • Clean cut"
    cut.use_fake_user = True
    cut.camera = None
    for collection in list(cut.collection.children):
        cut.collection.children.unlink(collection)
    cut.render.use_sequencer = True
    cut.render.filepath = "//work/assembly/view-"
    cut.view_settings.view_transform = "Standard"
    cut.view_settings.look = "None"
    strips = cut.sequence_editor.strips
    for i, (_, label, _) in enumerate(TIMELINE[:-1]):
        start, end = span(i)
        if i in STOCK:
            offset, n = trims[str(i)]
            strip = strips.new_movie(
                label + " • II / " + str(STOCK[i]), str(movie), 6, start - offset
            )
            strip.frame_offset_start = offset
            strip.frame_offset_end = strip.frame_duration - offset - n
            strip.filepath = "//assets/" + movie.name
            strip.transform.scale_x = strip.transform.scale_y = 1920 / 1152
        else:
            strip = strips.new_scene(label + " • III", scene, 7, 1)
            strip.frame_offset_start = start - 1
            strip.frame_offset_end = 9408 - end
            strip.scene_input = "CAMERA"
        assert (strip.frame_final_start, strip.frame_final_end) == (start, end + 1)
    cut.frame_set(217)
