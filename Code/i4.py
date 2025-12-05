import pytesseract
from PIL import Image

# Test OCR on a sample image
image = Image.new('RGB', (100, 50), (255, 255, 255))
text = pytesseract.image_to_string(image)

print("Extracted Text:", text)
