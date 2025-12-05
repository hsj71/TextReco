import cv2
import os

# Define the save directory
save_dir = "D:/Sources/MEProject/SharedTo/TextRecognization/code/img/"

# Ensure the directory exists
os.makedirs(save_dir, exist_ok=True)

# Load the grayscale image
image = cv2.imread("D:/Sources/MEProject/SharedTo/TextRecognization/code/img/s12.png", cv2.IMREAD_GRAYSCALE)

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
