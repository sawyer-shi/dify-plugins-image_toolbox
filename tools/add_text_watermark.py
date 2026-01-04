from typing import Any
from collections.abc import Generator
from io import BytesIO
import os

from dify_plugin import Tool
from dify_plugin.entities.tool import ToolInvokeMessage
from PIL import Image, ImageDraw, ImageFont


class AddTextWatermarkTool(Tool):
    """Add text watermark to images"""

    def _invoke(self, tool_parameters: dict[str, Any]) -> Generator[ToolInvokeMessage]:
        try:
            image_file = tool_parameters.get("image_file")
            if not image_file:
                yield self.create_text_message("Error: Missing required parameter 'image_file'")
                return

            text = tool_parameters.get("text")
            if not text:
                yield self.create_text_message("Error: Missing required parameter 'text'")
                return

            image = Image.open(BytesIO(image_file.blob))
            image_format = image.format

            if image.mode != 'RGBA':
                image = image.convert('RGBA')

            width, height = image.size

            txt_layer = Image.new('RGBA', (width, height), (0, 0, 0, 0))
            draw = ImageDraw.Draw(txt_layer)

            position = tool_parameters.get("position", "tile")
            opacity = tool_parameters.get("opacity", 40)
            color = tool_parameters.get("color", "#808080")
            font_size = tool_parameters.get("font_size", 30)

            font_path = os.path.join(os.path.dirname(__file__), '..', 'fonts', 'chinese_font.ttc')
            try:
                font = ImageFont.truetype(font_path, font_size)
            except IOError:
                try:
                    font = ImageFont.truetype("arial.ttf", font_size)
                except IOError:
                    font = ImageFont.load_default(font_size)

            text_bbox = draw.textbbox((0, 0), text, font=font)
            text_width = text_bbox[2] - text_bbox[0]
            text_height = text_bbox[3] - text_bbox[1]

            color = color.lstrip('#')
            r = int(color[0:2], 16)
            g = int(color[2:4], 16)
            b = int(color[4:6], 16)

            if position == 'tile':
                angle = -30
                step_x = int(text_width * 1.5)
                step_y = int(text_height * 1.5)

                text_img = Image.new('RGBA', (step_x, step_y), (0, 0, 0, 0))
                text_draw = ImageDraw.Draw(text_img)
                text_draw.text((0, 0), text, font=font, fill=(r, g, b, opacity))

                rotated_text = text_img.rotate(angle, expand=True)
                rt_width, rt_height = rotated_text.size

                for x in range(-rt_width, width, step_x):
                    for y in range(-rt_height, height, step_y):
                        txt_layer.paste(rotated_text, (x, y), rotated_text)

            elif position == 'center':
                x = (width - text_width) // 2
                y = (height - text_height) // 2
                draw.text((x, y), text, font=font, fill=(r, g, b, opacity))

            elif position == 'corners':
                positions = [
                    (10, 10),
                    (width - text_width - 10, 10),
                    (10, height - text_height - 10),
                    (width - text_width - 10, height - text_height - 10)
                ]
                for pos in positions:
                    draw.text(pos, text, font=font, fill=(r, g, b, opacity))

            elif position == 'tr':
                x = width - text_width - 10
                y = 10
                draw.text((x, y), text, font=font, fill=(r, g, b, opacity))

            elif position == 'tl':
                x = 10
                y = 10
                draw.text((x, y), text, font=font, fill=(r, g, b, opacity))

            elif position == 'br':
                x = width - text_width - 10
                y = height - text_height - 10
                draw.text((x, y), text, font=font, fill=(r, g, b, opacity))

            elif position == 'bl':
                x = 10
                y = height - text_height - 10
                draw.text((x, y), text, font=font, fill=(r, g, b, opacity))

            watermarked = Image.alpha_composite(image, txt_layer)

            if image_format in ['JPEG', 'JPG']:
                watermarked = watermarked.convert('RGB')

            buffer = BytesIO()
            watermarked.save(buffer, format=image_format or 'PNG', optimize=True)
            buffer.seek(0)

            output_filename = f"watermarked_{image_file.filename}"

            yield self.create_text_message("Text watermark added successfully.")

            yield self.create_json_message({
                "status": "success",
                "message": "Text watermark added successfully",
                "original_format": image_format
            })

            yield self.create_blob_message(
                blob=buffer.read(),
                meta={
                    "filename": output_filename,
                    "mime_type": image_file.mime_type
                }
            )

        except Exception as e:
            yield self.create_text_message(f"Failed to add text watermark: {str(e)}")
