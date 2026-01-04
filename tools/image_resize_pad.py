from typing import Any
from collections.abc import Generator
from io import BytesIO

from dify_plugin import Tool
from dify_plugin.entities.tool import ToolInvokeMessage
from PIL import Image

from .utils import get_target_size, create_output


class ImageResizePadTool(Tool):
    """Resize image using pad (object-fit: contain) strategy"""

    def _invoke(self, tool_parameters: dict[str, Any]) -> Generator[ToolInvokeMessage]:
        try:
            image_file = tool_parameters.get("image_file")
            if not image_file:
                yield self.create_text_message("Error: Missing required parameter 'image_file'")
                return

            target_size = get_target_size(tool_parameters)
            pad_color = tool_parameters.get("pad_color", "#FFFFFF")

            image = Image.open(BytesIO(image_file.blob))
            image_format = image.format

            image_copy = image.copy()
            image_copy.thumbnail(target_size, Image.Resampling.LANCZOS)

            background = Image.new('RGB', target_size, pad_color)
            x = (target_size[0] - image_copy.width) // 2
            y = (target_size[1] - image_copy.height) // 2
            background.paste(image_copy, (x, y))

            background.format = image_format
            yield from create_output(self, background, image_file, f"Image padded to {target_size[0]}x{target_size[1]} successfully.")

        except Exception as e:
            yield self.create_text_message(f"Failed to resize pad: {str(e)}")
