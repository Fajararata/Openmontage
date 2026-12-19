from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import patch

from tools import pixeldojo
from tools.tool_registry import ToolRegistry


class PixelDojoTest(TestCase):
    def test_routing(self):
        registry = ToolRegistry()
        self.assertEqual(set(registry.register_module(pixeldojo)), {"pixeldojo_image", "pixeldojo_video"})
        with TemporaryDirectory() as folder, patch.object(pixeldojo, "PixelDojo") as provider:
            api = provider.return_value
            api.submit.return_value = {"jobId": "job_123", "priceUsd": 0.1}
            api.wait.return_value = "https://cdn.example/out"

            def save(url, path):
                path.write_bytes(b"fixture")

            api.download.side_effect = save
            for i, (kind, model, field) in enumerate([
                ("image", "p-image", None), ("image", "p-image-edit", "images"),
                ("video", "p-video", None), ("video", "p-video", "image"),
            ]):
                tool = registry.get("pixeldojo_" + kind)
                url = "https://example.org/ref.jpg"
                data = {"prompt": "Sunset", "output_path": str(Path(folder) / str(i))}
                if field:
                    data["image_url"] = url
                result = tool.execute(data)
                self.assertTrue(result.success, result.error)
                self.assertEqual(api.submit.call_args.args, (model,))
                if field:
                    self.assertEqual(api.submit.call_args.kwargs[field], [url] if field == "images" else url)
                self.assertTrue(Path(result.artifacts[0]).exists())
            api.status.return_value = {"jobId": "job_123", "apiId": "p-video"}
            result = tool.execute({"job_id": "job_123", "output_path": str(Path(folder) / "resume.mp4")})
            self.assertTrue(result.success, result.error)
            self.assertFalse(tool.execute({"prompt": "Sunset", "duration": 21}).success)
            self.assertEqual(api.submit.call_count, 4)
