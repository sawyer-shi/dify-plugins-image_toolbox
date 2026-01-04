from typing import Any
from collections.abc import Generator
from io import BytesIO

from dify_plugin import Tool
from dify_plugin.entities.tool import ToolInvokeMessage
from PIL import Image

from .utils import create_output


class ConvertToPngTool(Tool):
    """Convert image to PNG format (preserves transparency)"""

    def _invoke(self, tool_parameters: dict[str, Any]) -> Generator[ToolInvokeMessage]:
        try:
            image_file = tool_parameters.get("image_file")
            if not image_file:
                yield self.create_text_message("Error: Missing required parameter 'image_file'")
                return

            image = Image.open(BytesIO(image_file.blob))
            image.format = 'PNG'

            yield from create_output(self, image, image_file, "Image converted to PNG successfully.")

        except Exception as e:
            yield self.create_text_message(f"Failed to convert to PNG: {str(e)}")
