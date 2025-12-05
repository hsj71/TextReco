import cv2
import pytesseract
from PIL import Image

# If using Windows, specify the path to Tesseract executable
pytesseract.pytesseract.tesseract_cmd ="D:\Software\Tesseract\tesseract.exe"

# Load image using OpenCV
image = cv2.imread("D:\Sources\MEProject\SharedTo\TextRecognization\code\img\s12.png")

# Convert to grayscale (improves accuracy)
gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)

# Apply thresholding (optional, can improve accuracy)
gray = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)[1]

# Save the preprocessed image (optional)
cv2.imwrite("processed1.png", gray)

# Extract text using Tesseract OCR
text = pytesseract.image_to_string(gray)

# Print extracted text
print(text)
