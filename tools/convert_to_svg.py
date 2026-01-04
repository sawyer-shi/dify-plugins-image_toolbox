from typing import Any
from collections.abc import Generator
from io import BytesIO
import base64

from dify_plugin import Tool
from dify_plugin.entities.tool import ToolInvokeMessage
from PIL import Image


class ConvertToSvgTool(Tool):
    """Convert image to SVG format (embeds as base64)"""

    def _invoke(self, tool_parameters: dict[str, Any]) -> Generator[ToolInvokeMessage]:
        try:
            image_file = tool_parameters.get("image_file")
            if not image_file:
                yield self.create_text_message("Error: Missing required parameter 'image_file'")
                return

            image = Image.open(BytesIO(image_file.blob))
            buffer = BytesIO()
            image.save(buffer, format='PNG')
            buffer.seek(0)
            image_bytes = buffer.read()
            base64_data = base64.b64encode(image_bytes).decode('utf-8')

            svg_template = f'''<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" 
     width="{image.width}" height="{image.height}" viewBox="0 0 {image.width} {image.height}">
  <image width="{image.width}" height="{image.height}" xlink:href="data:image/png;base64,{base64_data}"/>
</svg>'''

            svg_bytes = svg_template.encode('utf-8')

            yield self.create_text_message("Image converted to SVG successfully.")
            yield self.create_json_message({
                "width": image.width,
                "height": image.height,
                "format": "SVG"
            })
            yield self.create_blob_message(
                blob=svg_bytes,
                meta={
                    "filename": image_file.filename.rsplit('.', 1)[0] + '.svg',
                    "mime_type": "image/svg+xml"
                }
            )

        except Exception as e:
            yield self.create_text_message(f"Failed to convert to SVG: {str(e)}")
