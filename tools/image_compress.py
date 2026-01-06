from typing import Any
from collections.abc import Generator
from io import BytesIO

from dify_plugin import Tool
from dify_plugin.entities.tool import ToolInvokeMessage
from PIL import Image, ImageOps


class ImageCompressTool(Tool):
    """Compress image with intelligent format-based strategies"""

    def _invoke(self, tool_parameters: dict[str, Any]) -> Generator[ToolInvokeMessage]:
        try:
            image_file = tool_parameters.get("image_file")
            if not image_file:
                yield self.create_text_message("Error: Missing required parameter 'image_file'")
                return

            quality = tool_parameters.get("quality", 80)
            if quality is None or not isinstance(quality, int) or quality < 1 or quality > 100:
                quality = 80

            image = Image.open(BytesIO(image_file.blob))
            image = ImageOps.exif_transpose(image)

            original_format = image.format
            if not original_format:
                mime_type = image_file.mime_type.lower()
                if 'jpeg' in mime_type or 'jpg' in mime_type:
                    original_format = 'JPEG'
                elif 'png' in mime_type:
                    original_format = 'PNG'
                elif 'webp' in mime_type:
                    original_format = 'WEBP'
                elif 'gif' in mime_type:
                    original_format = 'GIF'
                elif 'bmp' in mime_type:
                    original_format = 'BMP'
                elif 'tiff' in mime_type:
                    original_format = 'TIFF'
                elif 'ico' in mime_type:
                    original_format = 'ICO'
                elif 'svg' in mime_type:
                    original_format = 'SVG'
                else:
                    filename_lower = image_file.filename.lower()
                    if filename_lower.endswith('.jpg') or filename_lower.endswith('.jpeg'):
                        original_format = 'JPEG'
                    elif filename_lower.endswith('.png'):
                        original_format = 'PNG'
                    elif filename_lower.endswith('.webp'):
                        original_format = 'WEBP'
                    elif filename_lower.endswith('.gif'):
                        original_format = 'GIF'
                    elif filename_lower.endswith('.bmp'):
                        original_format = 'BMP'
                    elif filename_lower.endswith('.tiff') or filename_lower.endswith('.tif'):
                        original_format = 'TIFF'
                    elif filename_lower.endswith('.ico'):
                        original_format = 'ICO'
                    elif filename_lower.endswith('.svg'):
                        original_format = 'SVG'
                    else:
                        original_format = 'PNG'

            original_size_mb = len(image_file.blob) / (1024 * 1024)

            buffer = BytesIO()
            compression_note = ""

            if original_format.upper() in ['JPEG', 'JPG', 'WEBP']:
                image.save(buffer, format=original_format, quality=quality, optimize=True)
                compression_note = f"Compressed with quality {quality}"
            elif original_format.upper() == 'PNG':
                if quality >= 90:
                    image.save(buffer, format='PNG', optimize=True)
                    compression_note = f"Compressed with lossless optimization (quality {quality})"
                else:
                    quantized = image.quantize(colors=256) if image.mode != 'P' else image
                    quantized.save(buffer, format='PNG', optimize=True)
                    compression_note = f"Compressed with quantization (quality {quality})"
            elif original_format.upper() in ['SVG', 'GIF', 'ICO']:
                buffer.write(image_file.blob)
                compression_note = f"Compression skipped for {original_format} format"
            else:
                if image.mode in ('RGBA', 'LA', 'P'):
                    image = image.convert('RGBA')
                else:
                    image = image.convert('RGB')
                image.save(buffer, format=original_format, optimize=True)
                compression_note = f"Compressed with optimization (quality {quality})"

            buffer.seek(0)
            output_size_mb = len(buffer.getvalue()) / (1024 * 1024)

            if output_size_mb >= original_size_mb:
                compression_note = "Image cannot be compressed further"
                yield self.create_text_message(f"{compression_note}.\n\nInput: Format={original_format}, Size={original_size_mb:.2f}M\nOutput: Format={original_format}, Size={original_size_mb:.2f}M (Original image returned)")
                yield self.create_json_message({
                    "width": image.width,
                    "height": image.height,
                    "format": original_format,
                    "original_format": original_format,
                    "original_size_mb": round(original_size_mb, 2),
                    "output_size_mb": round(original_size_mb, 2),
                    "quality": quality,
                    "compression_method": compression_note
                })
                yield self.create_blob_message(
                    blob=image_file.blob,
                    meta={
                        "filename": image_file.filename,
                        "mime_type": image_file.mime_type
                    }
                )
            else:
                yield self.create_text_message(f"{compression_note}.\n\nInput: Format={original_format}, Size={original_size_mb:.2f}M\nOutput: Format={original_format}, Size={output_size_mb:.2f}M")
                yield self.create_json_message({
                    "width": image.width,
                    "height": image.height,
                    "format": original_format,
                    "original_format": original_format,
                    "original_size_mb": round(original_size_mb, 2),
                    "output_size_mb": round(output_size_mb, 2),
                    "quality": quality,
                    "compression_method": compression_note
                })
                yield self.create_blob_message(
                    blob=buffer.read(),
                    meta={
                        "filename": image_file.filename,
                        "mime_type": image_file.mime_type
                    }
                )

        except Exception as e:
            yield self.create_text_message(f"Failed to compress image: {str(e)}")
