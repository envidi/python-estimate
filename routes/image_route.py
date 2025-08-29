from fastapi import APIRouter, Response
from schema.image import ImageRequest
from controllers.image_controller import process_overlay

router = APIRouter(prefix="/image", tags=["Image"])

@router.post("/overlay")
async def process_image(request: ImageRequest):
    output = process_overlay(request.image_urls, request.target_colors, request.upscale_factor)
    return output