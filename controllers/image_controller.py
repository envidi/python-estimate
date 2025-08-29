from io import BytesIO
from  services.image_services import load_image_from_url,remove_white_background, combineOverlay,change_color_and_sharpen
from fastapi.responses import Response

def process_overlay(image_urls: str, target_colors, upscale_factor: int = 2):
   
    base_img = change_color_and_sharpen(
        image_urls[0],
        target_color=target_colors[0],
        upscale_factor=upscale_factor
    )

    for idx in range(1, len(image_urls)):
        overlay_img = change_color_and_sharpen(
            image_urls[idx],
            target_color=target_colors[idx],
            upscale_factor=upscale_factor
        )

        overlay_img = remove_white_background(overlay_img)

        base_img = combineOverlay(base_img, overlay_img)
    # base_img.save("output-new-2.png", "PNG")

    # return []
    buffer = BytesIO()
    base_img.save(buffer, format="PNG")
    buffer.seek(0)
    return Response(buffer.getvalue(), media_type="image/png") 