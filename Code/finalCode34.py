import cv2
import os
import pytesseract
from PIL import Image

# Define the save directory
save_dir = "10diff/"

# Ensure the directory exists
os.makedirs(save_dir, exist_ok=True)

# Load the grayscale image
image = cv2.imread("img/s12.png", cv2.IMREAD_GRAYSCALE)

# List of different thresholding techniques
thresholding_methods = {
    "binary": cv2.THRESH_BINARY,
    "binary_inv": cv2.THRESH_BINARY_INV,
    "trunc": cv2.THRESH_TRUNC,
    "tozero": cv2.THRESH_TOZERO,
    "tozero_inv": cv2.THRESH_TOZERO_INV,
    "otsu": cv2.THRESH_BINARY + cv2.THRESH_OTSU,
    "otsu_inv": cv2.THRESH_BINARY_INV + cv2.THRESH_OTSU,
    "adaptive_mean": "adaptive_mean",
    "adaptive_gaussian": "adaptive_gaussian",
    "custom_threshold": "custom"
}

# Apply thresholding and save images
for i, (name, method) in enumerate(thresholding_methods.items()):
    if method == "adaptive_mean":
        result = cv2.adaptiveThreshold(image, 255, cv2.ADAPTIVE_THRESH_MEAN_C, cv2.THRESH_BINARY, 11, 2)
    elif method == "adaptive_gaussian":
        result = cv2.adaptiveThreshold(image, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C, cv2.THRESH_BINARY, 11, 2)
    elif method == "custom":
        _, result = cv2.threshold(image, 127, 255, cv2.THRESH_BINARY)  # Example custom threshold of 127
    else:
        _, result = cv2.threshold(image, 0, 255, method)

    # Define the full file path
    filename = os.path.join(save_dir, f"threshold_{i+1}_{name}.jpg")

    # Save the thresholded image
    cv2.imwrite(filename, result)
    print(f"Saved: {filename}")

print("Thresholding complete! Images saved in:", save_dir)

#                                               part2
# Set Tesseract-OCR executable path
pytesseract.pytesseract.tesseract_cmd = "D:/Software/Tesseract/tesseract.exe"

# Folder containing images
image_folder = "10diff/"
output_folder = "text/"

# Create output folder if not exists
os.makedirs(output_folder, exist_ok=True)

# Loop through all files in the folder
for filename in os.listdir(image_folder):
    if filename.lower().endswith((".png", ".jpg", ".jpeg", ".bmp", ".tiff")):  # Filter image files
        image_path = os.path.join(image_folder, filename)

        # Read the image
        image = cv2.imread(image_path)

        # Convert to grayscale
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)

        # Apply thresholding for better accuracy
        gray = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)[1]

        # Extract text using OCR
        extracted_text = pytesseract.image_to_string(gray)

        # Save extracted text to a file
        text_filename = os.path.join(output_folder, f"{os.path.splitext(filename)[0]}.txt")
        with open(text_filename, "w", encoding="utf-8") as text_file:
            text_file.write(extracted_text)

        print(f"Processed: {filename} -> {text_filename}")

print("OCR process completed for all images!")

#                                                             part3
# Path to the image
image_path = "img/s12.png"

# Extract directory and filename without extension
image_dir = os.path.dirname(image_path)  # Folder where s12.png is located
image_name = os.path.splitext(os.path.basename(image_path))[0]  # Extract "s12" from "s12.png"

# Read image
image = cv2.imread(image_path)

# Convert to grayscale
gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)

# Apply thresholding (optional)
gray = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)[1]

# Save preprocessed image (optional)
cv2.imwrite(os.path.join(image_dir, f"{image_name}_processed.png"), gray)

# Extract text using Tesseract OCR
text = pytesseract.image_to_string(gray)

# Print extracted text
print("Extracted Text:\n", text)

# Save extracted text in the same folder as the image
output_file = os.path.join(image_dir, f"{image_name}.txt")
with open(output_file, "w", encoding="utf-8") as file:
    file.write(text)

print(f"Extracted text saved to: {output_file}")
