"""Link the five external FLAC tracks to the locked Blender timeline."""

from soundtrack import FILM, STEMS, TRACKS


def add_soundtrack(scene):
    strips = scene.sequence_editor_create().strips
    assert not len(strips)
    for channel, (label, filename) in enumerate(TRACKS, 1):
        strip = strips.new_sound(label, str(STEMS / filename), channel, 1)
        assert strip.frame_duration == scene.frame_end == 8928
        strip.sound.filepath = "//soundtrack/" + filename
    scene.sync_mode = "AUDIO_SYNC"
    # The grade, charts and captions live in the finished MP4. Only use its
    # picture for review, sharing the same five sound datablocks as the camera.
    if FILM.is_file():
        review = scene.copy()
        review.name = "Ten High • Picture review"
        review.use_fake_user = True
        review.camera = None
        for collection in list(review.collection.children):
            review.collection.children.unlink(collection)
        review.render.resolution_y = 1080
        review.render.use_sequencer = True
        review.render.filepath = "//work/review/view-"
        review.view_settings.view_transform = "Standard"
        review.view_settings.look = "None"
        video = review.sequence_editor.strips.new_movie(
            "Finished picture", str(FILM), 6, 1
        )
        assert video.frame_duration == scene.frame_end
        video.filepath = "//" + FILM.name
