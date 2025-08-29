from pydantic import BaseModel, field_validator
from typing import List


class ImageRequest(BaseModel):
    image_urls: List[str]
    target_colors: List[str] = ["red", "blue"]
    upscale_factor: int = 2
    
    @field_validator("target_colors")
    @classmethod
    def validate_min_colors(cls, v):
        if len(v) < 2:
            raise ValueError("At least two colors")
        return v