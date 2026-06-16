from typing import Any
from collections.abc import Generator
from io import BytesIO

from dify_plugin import Tool
from dify_plugin.entities.tool import ToolInvokeMessage
from PIL import Image
import requests


class AddIconWatermarkTool(Tool):
    """Add icon watermark to images"""

    @staticmethod
    def _to_int(value: Any, default: int) -> int:
        if value is None or value == "":
            return default
        return int(value)

    @staticmethod
    def _clamp(value: int, minimum: int, maximum: int) -> int:
        return max(minimum, min(value, maximum))


    def _invoke(self, tool_parameters: dict[str, Any]) -> Generator[ToolInvokeMessage]:
        try:
            image_file = tool_parameters.get("image_file")
            if not image_file:
                yield self.create_text_message("Error: Missing required parameter 'image_file'")
                return

            icon_file = tool_parameters.get("icon_file")
            icon_url = tool_parameters.get("icon_url")
            
            if not icon_file and not icon_url:
                yield self.create_text_message("Error: Either icon_file or icon_url must be provided.")
                return

            base_image = Image.open(BytesIO(image_file.blob))
            base_format = base_image.format
            base_image = base_image.convert('RGBA')
            base_width, base_height = base_image.size
            
            if icon_file:
                icon = Image.open(BytesIO(icon_file.blob))
            else:
                response = requests.get(icon_url, timeout=10)
                response.raise_for_status()
                icon = Image.open(BytesIO(response.content))
            
            icon = icon.convert('RGBA')
            
            scale = tool_parameters.get("scale", 20)
            position = tool_parameters.get("position", "bottom_right")
            opacity = tool_parameters.get("opacity", 200)
            
            target_width = int(base_width * (scale / 100))
            w_percent = (target_width / float(icon.size[0]))
            h_size = int((float(icon.size[1]) * float(w_percent)))
            icon = icon.resize((target_width, h_size), Image.Resampling.LANCZOS)
            
            if icon.mode != 'RGBA':
                icon = icon.convert('RGBA')
            
            r, g, b, a = icon.split()
            a = a.point(lambda p: p * opacity // 255)
            icon = Image.merge('RGBA', (r, g, b, a))
            
            icon_width, icon_height = icon.size
            
            if position == 'center':
                x = (base_width - icon_width) // 2
                y = (base_height - icon_height) // 2
            elif position == 'top_left':
                x = 10
                y = 10
            elif position == 'top_right':
                x = base_width - icon_width - 10
                y = 10
            elif position == 'bottom_right':
                x = base_width - icon_width - 10
                y = base_height - icon_height - 10
            elif position == 'bottom_left':
                x = 10
                y = base_height - icon_height - 10
            elif position == 'custom':
                x = self._to_int(tool_parameters.get("x"), 0)
                y = self._to_int(tool_parameters.get("y"), 0)
            else:
                x = base_width - icon_width - 10
                y = base_height - icon_height - 10

            x = self._clamp(x, 0, max(base_width - icon_width, 0))
            y = self._clamp(y, 0, max(base_height - icon_height, 0))
            
            watermark_layer = Image.new('RGBA', base_image.size, (0, 0, 0, 0))
            watermark_layer.paste(icon, (x, y), icon)
            
            watermarked = Image.alpha_composite(base_image, watermark_layer)
            
            if base_format in ['JPEG', 'JPG']:
                watermarked = watermarked.convert('RGB')
            
            buffer = BytesIO()
            watermarked.save(buffer, format=base_format or 'PNG', optimize=True)
            buffer.seek(0)
            
            output_filename = f"watermarked_{image_file.filename}"
            
            yield self.create_text_message("Icon watermark added successfully.")
            
            yield self.create_json_message({
                "status": "success",
                "message": "Icon watermark added successfully",
                "original_format": base_format,
                "position": {
                    "x": x,
                    "y": y
                }
            })
            
            yield self.create_blob_message(
                blob=buffer.read(),
                meta={
                    "filename": output_filename,
                    "mime_type": image_file.mime_type
                }
            )

        except requests.exceptions.RequestException as e:
            yield self.create_text_message(f"Failed to download icon: {str(e)}")
        except Exception as e:
            yield self.create_text_message(f"Failed to add icon watermark: {str(e)}")
