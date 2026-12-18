from PIL import Image, ImageFilter

BLUR_RADIUS = 2.0

def gaussian_blur(image: Image.Image) -> Image.Image:
    return image.filter(ImageFilter.GaussianBlur(radius=BLUR_RADIUS))
