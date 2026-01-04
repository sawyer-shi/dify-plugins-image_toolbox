# Image Watermark

A powerful Dify plugin providing comprehensive **local** image watermarking capabilities. All watermarking operations are performed entirely on your local machine without requiring any external services, API keys, or internet connection, ensuring maximum data security and privacy. Supports adding text and icon watermarks to images with customizable parameters including position, opacity, color, font size, and scale.

## Version Information

- **Current Version**: v0.0.1
- **Release Date**: 2026-01-01
- **Compatibility**: Dify Plugin Framework
- **Python Version**: 3.12

### Version History
- **v0.0.1** (2026-01-01): Initial release with text and icon watermarking capabilities

## Quick Start

1. Download the image_watermark plugin from the Dify marketplace
2. Install the plugin in your Dify environment
3. Start adding watermarks to your images immediately

## Key Features

- **100% Local Processing**: All watermarking operations are performed entirely on your local machine
- **No External Services Required**: No need to connect to any external services or third-party APIs
- **No API Key Needed**: Completely free to use without any API key configuration
- **Maximum Data Security**: Your images never leave your local environment, ensuring complete privacy and security
- **Zero Network Dependencies**: Works offline without requiring internet connection

## Core Features

### Text Watermarking
- **Add Text Watermark**: Add customizable text watermarks to images
- **Multiple Positions**: Center, corners, or tile across the entire image
- **Customizable Opacity**: Adjust watermark transparency (0-255)
- **Color Options**: Choose from 5 predefined colors (Gray, Red, Green, Blue, Yellow)
- **Font Size Control**: Adjust text size to fit your needs
- **Chinese Font Support**: Built-in Chinese font to prevent garbled text

### Icon Watermarking
- **Add Icon Watermark**: Add icon or logo watermarks to images
- **Multiple Input Methods**: Upload icon file or provide icon URL
- **Flexible Positioning**: Center, top-left, or bottom-right placement
- **Scale Control**: Adjust icon size as a percentage of base image width (1-100%)
- **Opacity Adjustment**: Fine-tune watermark transparency (0-255)

## Technical Advantages

- **Local Processing**: All watermarking is performed locally without external dependencies
- **High-Quality Output**: Maintains original image quality while adding watermarks
- **Flexible Options**: Various configuration options for different use cases
- **Error Handling**: Robust error handling with informative messages
- **Secure Processing**: Images are processed securely without data retention
- **Chinese Font Support**: Prevents garbled text for Chinese characters

## Requirements

- Python 3.12
- Dify Platform access
- Required Python packages (installed via requirements.txt)

## Installation & Configuration

1. Install the required dependencies:
   ```bash
   pip install -r requirements.txt
   ```

2. Install the plugin in your Dify environment following the standard plugin installation process

## Usage

The plugin provides two main tools for watermarking images:

### 1. Add Text Watermark (add_text_watermark)
Add customizable text watermarks to images.
- **Parameters**:
  - `image_file`: The original image file to add watermark (required)
  - `text`: The text content of the watermark (required)
  - `position`: The position of the watermark (optional, default: tile)
    - `center`: Center of the image
    - `corners`: All four corners
    - `br`: Bottom right
    - `bl`: Bottom left
    - `tr`: Top right
    - `tl`: Top left
    - `tile`: Tile across the entire image (default)
  - `opacity`: The opacity of the watermark (optional, default: 40, range: 0-255)
  - `color`: The color of the watermark (optional, default: #808080)
    - `Gray`: #808080
    - `Red`: #FF0000
    - `Green`: #00FF00
    - `Blue`: #0000FF
    - `Yellow`: #FFFF00
  - `font_size`: The font size of the watermark (optional, default: 30, range: 1+)
- **Features**:
  - Supports Chinese text with built-in font
  - Tile mode with rotation for full-screen watermarking
  - Multiple positioning options for flexibility
  - Adjustable transparency and color

### 2. Add Icon Watermark (add_icon_watermark)
Add icon or logo watermarks to images.
- **Parameters**:
  - `image_file`: The base image file to add watermark (required)
  - `icon_file`: The logo image file for watermark (optional, recommended: png or jpg)
  - `icon_url`: The URL of the logo image for watermark (optional)
  - `scale`: The scale of the logo as percentage of base image width (optional, default: 20, range: 1-100)
  - `position`: The position of the watermark (optional, default: bottom_right)
    - `center`: Center of the image
    - `top_left`: Top left corner
    - `bottom_right`: Bottom right corner (default)
  - `opacity`: The opacity of the watermark (optional, default: 200, range: 0-255)
- **Features**:
  - Supports both file upload and URL input
  - Flexible scaling based on image width
  - Multiple positioning options
  - Preserves icon transparency

## Notes

- All watermarking is performed locally without uploading images to external services
- The plugin includes a Chinese font to prevent garbled text
- For text watermarking, the tile mode rotates text at -30 degrees for better coverage
- For icon watermarking, either icon_file or icon_url must be provided
- Large images may take longer to process depending on their size and complexity
- The quality of output images depends on the quality of the input images

## Developer Information

- **Author**: `https://github.com/sawyer-shi`
- **Email**: sawyer36@foxmail.com
- **License**: Apache License 2.0
- **Source Code**: `https://github.com/sawyer-shi/dify-plugins-image_watermark`
- **Support**: Through Dify platform and GitHub Issues

## License Notice

This project is licensed under the Apache License 2.0. See the [LICENSE](LICENSE) file for the full license text.

---

**Ready to protect your images with watermarks?**
