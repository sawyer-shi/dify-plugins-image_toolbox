from typing import Any
from collections.abc import Generator
from io import BytesIO

from dify_plugin import Tool
from dify_plugin.entities.tool import ToolInvokeMessage
from PIL import Image


class ConvertToIcoTool(Tool):
    """Convert image to ICO format with multiple sizes"""

    def _invoke(self, tool_parameters: dict[str, Any]) -> Generator[ToolInvokeMessage]:
        try:
            image_file = tool_parameters.get("image_file")
            if not image_file:
                yield self.create_text_message("Error: Missing required parameter 'image_file'")
                return

            image = Image.open(BytesIO(image_file.blob))
            sizes = [(16, 16), (32, 32), (48, 48), (256, 256), (512, 512)]

            buffer = BytesIO()
            image.save(buffer, format='ICO', sizes=sizes)
            buffer.seek(0)

            yield self.create_text_message("Image converted to ICO successfully.")
            yield self.create_json_message({
                "width": image.width,
                "height": image.height,
                "format": "ICO",
                "sizes": sizes
            })
            yield self.create_blob_message(
                blob=buffer.read(),
                meta={
                    "filename": image_file.filename.rsplit('.', 1)[0] + '.ico',
                    "mime_type": "image/x-icon"
                }
            )

        except Exception as e:
            yield self.create_text_message(f"Failed to convert to ICO: {str(e)}")
