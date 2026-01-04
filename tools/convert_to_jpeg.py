from typing import Any
from collections.abc import Generator
from io import BytesIO

from dify_plugin import Tool
from dify_plugin.entities.tool import ToolInvokeMessage
from PIL import Image

from .utils import create_output, handle_transparency


class ConvertToJpegTool(Tool):
    """Convert image to JPEG format (handles transparency)"""

    def _invoke(self, tool_parameters: dict[str, Any]) -> Generator[ToolInvokeMessage]:
        try:
            image_file = tool_parameters.get("image_file")
            if not image_file:
                yield self.create_text_message("Error: Missing required parameter 'image_file'")
                return

            image = Image.open(BytesIO(image_file.blob))
            image = handle_transparency(image)
            image.format = 'JPEG'

            yield from create_output(self, image, image_file, "Image converted to JPEG successfully.")

        except Exception as e:
            yield self.create_text_message(f"Failed to convert to JPEG: {str(e)}")
