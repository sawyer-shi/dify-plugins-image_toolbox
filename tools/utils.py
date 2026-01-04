from typing import Any
from collections.abc import Generator
from io import BytesIO

from dify_plugin import Tool
from dify_plugin.entities.tool import ToolInvokeMessage
from dify_plugin.file.file import File
from PIL import Image


PRESET_SIZES = {
    "1_inch": (295, 413),
    "1_inch_large": (390, 567),
    "2_inch": (413, 579),
    "2_inch_small": (413, 531)
}


def get_target_size(tool_parameters: dict[str, Any]) -> tuple[int, int]:
    """Get target size from preset or custom dimensions"""
    preset_size = tool_parameters.get("preset_size", "none")
    custom_width = tool_parameters.get("custom_width", 0)
    custom_height = tool_parameters.get("custom_height", 0)

    if preset_size != "none" and preset_size in PRESET_SIZES:
        return PRESET_SIZES[preset_size]
    elif custom_width > 0 and custom_height > 0:
        return (custom_width, custom_height)
    else:
        raise ValueError("Must provide either a Preset Size or Custom Dimensions.")


def create_output(tool: Tool, image: Image.Image, original_file: File, message: str, output_format: str = None, file_extension: str = None) -> Generator[ToolInvokeMessage]:
    """Create standard Dify output messages"""
    buffer = BytesIO()
    image_format = output_format or image.format or 'PNG'
    image.save(buffer, format=image_format, optimize=True)
    buffer.seek(0)

    original_size_mb = len(original_file.blob) / (1024 * 1024)
    output_size_mb = len(buffer.getvalue()) / (1024 * 1024)

    if file_extension is None:
        file_extension = image_format.lower()
        if file_extension == 'jpeg':
            file_extension = 'jpg'

    mime_type = f"image/{file_extension}"
    if file_extension == 'jpg':
        mime_type = 'image/jpeg'

    yield tool.create_text_message(f"{message}\n\nInput: Format={original_file.mime_type.split('/')[-1].upper()}, Size={original_size_mb:.2f}M\nOutput: Format={image_format}, Size={output_size_mb:.2f}M")
    yield tool.create_json_message({
        "width": image.width,
        "height": image.height,
        "format": image_format,
        "original_format": original_file.mime_type.split('/')[-1].upper(),
        "original_size_mb": round(original_size_mb, 2),
        "output_size_mb": round(output_size_mb, 2)
    })
    yield tool.create_blob_message(
        blob=buffer.read(),
        meta={
            "filename": f"{original_file.filename.rsplit('.', 1)[0]}.{file_extension}",
            "mime_type": mime_type
        }
    )


def handle_transparency(image: Image.Image) -> Image.Image:
    """Handle transparency by compositing over white background"""
    if image.mode in ('RGBA', 'LA', 'P'):
        background = Image.new('RGB', image.size, (255, 255, 255))
        if image.mode == 'P':
            image = image.convert('RGBA')
        background.paste(image, mask=image.split()[-1])
        return background
    return image.convert('RGB')
