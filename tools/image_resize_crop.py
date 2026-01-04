from typing import Any
from collections.abc import Generator
from io import BytesIO

from dify_plugin import Tool
from dify_plugin.entities.tool import ToolInvokeMessage
from PIL import Image, ImageOps

from .utils import get_target_size, create_output


class ImageResizeCropTool(Tool):
    """Resize image using crop (object-fit: cover) strategy"""

    def _invoke(self, tool_parameters: dict[str, Any]) -> Generator[ToolInvokeMessage]:
        try:
            image_file = tool_parameters.get("image_file")
            if not image_file:
                yield self.create_text_message("Error: Missing required parameter 'image_file'")
                return

            target_size = get_target_size(tool_parameters)
            image = Image.open(BytesIO(image_file.blob))
            image_format = image.format

            resized = ImageOps.fit(image, target_size, method=Image.Resampling.LANCZOS, bleed=0.0, centering=(0.5, 0.5))
            resized.format = image_format

            yield from create_output(self, resized, image_file, f"Image cropped to {target_size[0]}x{target_size[1]} successfully.")

        except Exception as e:
            yield self.create_text_message(f"Failed to resize crop: {str(e)}")
