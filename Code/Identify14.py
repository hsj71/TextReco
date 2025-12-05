import cv2
import pytesseract
from PIL import Image
#pip install pytesseract opencv-python pillow
#install tesseract.exe

# If using Windows, specify the path to Tesseract executable
pytesseract.pytesseract.tesseract_cmd = "D:/Software/Tesseract/tesseract.exe"

# Load image using OpenCV
image_path = "D:/Sources/MEProject/SharedTo/TextRecognization/code/img/s12.png"
image = cv2.imread(image_path)

# Convert to grayscale (improves accuracy)
gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)

# Apply thresholding (optional, can improve accuracy)
gray = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)[1]

# Save the preprocessed image (optional)
cv2.imwrite("processed1.png", gray)

# Extract text using Tesseract OCR
text = pytesseract.image_to_string(gray)

# Print extracted text
print("Extracted Text:\n", text)

# Save extracted text to a file
output_file = "extracted_text.txt"
with open(output_file, "w", encoding="utf-8") as file:
    file.write(text)

print(f"Extracted text saved to {output_file}")
