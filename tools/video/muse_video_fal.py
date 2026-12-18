"""Meta Muse Video 2 hosted by fal."""

from tools.fal_media import FalMedia

_OPERATIONS = ("text_to_video", "image_to_video", "reference_to_video", "video_to_video")


class MuseVideoFal(FalMedia):
    name = "muse_video_fal"
    capability = "video_generation"
    capabilities = list(_OPERATIONS)
    supports = dict.fromkeys(
        [*_OPERATIONS, "reference_audio", "video_edit"],
        True,
    )
    best_for = [
        "Meta Muse Video 2 clips of 4-30 seconds at 720p, including "
        "@Image/@Video/@Audio reference prompts and video edits, using a fal account"
    ]
    routes = {
        "muse-video-2": {
            op: f"meta/muse-video-2/{op.replace('_', '-')}" for op in _OPERATIONS
        }
    }
