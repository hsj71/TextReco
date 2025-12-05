import tkinter as tk
from tkinter import filedialog, Canvas, Frame, Scrollbar
from PIL import Image, ImageTk
import os
import cv2
import pytesseract
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from langdetect import detect
from googletrans import Translator

def translate_to_english(hindi_text):
    """
    Translates Hindi text to English using Google Translate API.
    """
    if not hindi_text.strip():
        return "\u26a0\ufe0f No text to translate."

    translator = Translator()
    try:
        result = translator.translate(hindi_text, src='hi', dest='en')
        return result.text
    except Exception as e:
        return f"\u274c Translation failed: {e}"
    
def smart_translate_to_english(text):
    """
    Detects the language automatically and translates to English.
    Supports Hindi (Devanagari) or transliterated Latin script (like 'nahi').
    """
    if not text.strip():
        return "⚠️ No text to translate."

    translator = Translator()
    try:
        detected_lang = translator.detect(text).lang
        result = translator.translate(text, src=detected_lang, dest='en')
        return result.text
    except Exception as e:
        return f"❌ Translation failed: {e}"
    
class MaxWindowApp:
    def __init__(self, root):
        self.file_path = None
        self.folder_path = None
        self.sav_path=None
        self.textmsg=None
        
        self.root = root
        self.root.title("Tkinter Interface")
        self.root.state('zoomed')  # Maximized window

        # Configure grid layout
        self.root.rowconfigure(1, weight=1)
        self.root.columnconfigure(1, weight=1)

        # Title bar (Label 1)
        self.label1 = tk.Label(root, text="Text Information Extraction from Images", bg="lightblue", font=("Arial", 20), height=2)
        self.label1.grid(row=0, column=0, columnspan=3, sticky="nsew")

        # Navbar (Label 2)
        self.navbar = tk.Frame(root, bg="lightgray", width=100)
        self.navbar.grid(row=1, column=0, sticky="nsew")
        self.create_navbar_buttons()
        
        # Display Area (Left Half)
        self.display_area = tk.Frame(root, bg="white")
        self.display_area.grid(row=1, column=1, sticky="nsew")

        # Display Area 3 (Right Half)
        # Create a Frame to act as scrollable container
        self.display_area3 = tk.Frame(root, bg="black")
        self.display_area3.grid(row=1, column=2, sticky="nsew")

        # Canvas inside the display_area3
        self.canvas3 = Canvas(self.display_area3, bg="black", highlightthickness=0)
        self.scrollbar3 = Scrollbar(self.display_area3, orient="vertical", command=self.canvas3.yview)
        self.canvas3.configure(yscrollcommand=self.scrollbar3.set)

        # Frame to contain the actual text Label
        self.scrollable_text_frame = Frame(self.canvas3, bg="black")
        self.canvas3.create_window((0, 0), window=self.scrollable_text_frame, anchor="nw")

        # Bind resize
        self.scrollable_text_frame.bind(
            "<Configure>",
            lambda e: self.canvas3.configure(scrollregion=self.canvas3.bbox("all"))
        )

        # Pack canvas and scrollbar
        self.canvas3.pack(side="left", fill="both", expand=True)
        self.scrollbar3.pack(side="right", fill="y")

        # Add text label (initially empty)
        self.text_label = tk.Label(self.scrollable_text_frame, text="", fg="white", bg="black", font=("Arial", 14), anchor="nw", justify="left", wraplength=400)
        self.text_label.pack(fill="both", expand=True, padx=10, pady=10)


        # Make both columns take half the space
        self.root.columnconfigure(1, weight=1)
        self.root.columnconfigure(2, weight=1)
        
        self.text_label.config(text="Your text here")
        
        # Scrollable image display setup
        self.setup_scrollable_image_display()
        #self.setup_scrollable_image_display2()

        # Store image references to prevent garbage collection
        self.image_refs = []
        
    def create_navbar_buttons(self):
        button_font = ("Arial", 12)

        btn_params = dict(
            master=self.navbar,
            width=20,
            font=button_font,
            anchor="center",
        )

        tk.Button(**btn_params, text="Load Image", command=self.load_image).pack(fill='x', padx=10, pady=5)
        tk.Button(**btn_params, text="Extract Text", command=self.ext_text).pack(fill='x', padx=10, pady=5)
        tk.Button(**btn_params, text="Load Folder", command=self.load_folder).pack(fill='x', padx=10, pady=5)
        tk.Button(**btn_params, text="Clear Display", command=self.clear_display).pack(fill='x', padx=10, pady=5)
        tk.Button(**btn_params, text="Storage Path", command=self.selectSavePath).pack(fill='x', padx=10, pady=5)
        tk.Button(**btn_params, text="10 Simulations", command=self.thresholds).pack(fill='x', padx=10, pady=5)
        tk.Button(**btn_params, text="Bar Graph", command=self.show_accuracy_graph).pack(fill='x', padx=10, pady=5)
        tk.Button(**btn_params, text="Line Graph", command=self.show_accuracy_graph2).pack(fill='x', padx=10, pady=5)
        tk.Button(**btn_params, text="Refresh", command=self.refresh_app).pack(fill='x', padx=10, pady=5)
        tk.Button(**btn_params, text="Translate to English", command=self.translate_text).pack(fill='x', padx=10, pady=5)
        tk.Button(**btn_params, text="Smart Translate", command=self.translate_text2).pack(fill='x', padx=10, pady=5)
        
    def translate_text(self):
        if not self.textmsg:
            self.displayText("⚠️ No text found. Extract text first.")
            return

        text = self.textmsg
        if isinstance(text, tuple):
            text = "\n".join(map(str, text))

        translated_text = translate_to_english(text)
        self.displayText(("🌐 Translated to English:\n", translated_text))
        
    def translate_text2(self):
        if not self.textmsg:
            self.displayText("⚠️ No text found. Extract text first.")
            return

        text = self.textmsg
        if isinstance(text, tuple):
            text = "\n".join(map(str, text))

        translated_text = smart_translate_to_english(text)
        self.displayText(("🌐 Translated to English:\n", translated_text))


    def setup_scrollable_image_display(self):
        # Scrollable canvas inside display_area
        self.canvas = Canvas(self.display_area, bg="white")
        self.scrollbar = Scrollbar(self.display_area, orient="vertical", command=self.canvas.yview)
        self.scrollable_frame = Frame(self.canvas, bg="white")

        self.scrollable_frame.bind(
            "<Configure>",
            lambda e: self.canvas.configure(scrollregion=self.canvas.bbox("all"))
        )

        self.canvas.create_window((0, 0), window=self.scrollable_frame, anchor="nw")
        self.canvas.configure(yscrollcommand=self.scrollbar.set)

        self.scrollbar.pack(side="right", fill="y")
        self.canvas.pack(side="left", fill="both", expand=True)
        
        self.root.grid_columnconfigure(1, weight=1, minsize=300)
        self.root.grid_columnconfigure(2, weight=1, minsize=300)

    def setup_scrollable_image_display2(self):
        # Scrollable canvas inside display_area
        self.canvas = Canvas(self.display_area3, bg="white")
        self.scrollbar = Scrollbar(self.display_area3, orient="vertical", command=self.canvas.yview)
        self.scrollable_frame = Frame(self.canvas, bg="white")

        self.scrollable_frame.bind(
            "<Configure>",
            lambda e: self.canvas.configure(scrollregion=self.canvas.bbox("all"))
        )

        self.canvas.create_window((0, 0), window=self.scrollable_frame, anchor="nw")
        self.canvas.configure(yscrollcommand=self.scrollbar.set)

        self.scrollbar.pack(side="right", fill="y")
        self.canvas.pack(side="left", fill="both", expand=True)
        
        self.root.grid_columnconfigure(1, weight=1, minsize=300)
        self.root.grid_columnconfigure(2, weight=1, minsize=300)

    def selectSavePath(self):
        sav_path=filedialog.askdirectory()
        self.sav_path=sav_path

    def load_image(self):
        file_path = filedialog.askopenfilename(filetypes=[("Image files", "*.png *.jpg *.jpeg *.bmp")])
        self.file_path=file_path
        if file_path:
            image = Image.open(file_path)
            image = image.resize((500, 400))
            tk_image = ImageTk.PhotoImage(image)

            # Store reference to avoid garbage collection
            if not hasattr(self, 'image_refs'):
                self.image_refs = []
            self.image_refs.append(tk_image)

            lbl = tk.Label(self.scrollable_frame, image=tk_image, bg="white", cursor="hand2")
            lbl.pack(pady=5)
            lbl.bind("<Button-1>", lambda e, path=file_path: self.display_full_image(path))
            msg=("\nImage Loaded Successfully from:",self.file_path )
            self.displayText(msg)


    def load_folder(self):
        folder_path = filedialog.askdirectory()
        self.folder_path=folder_path
        if folder_path:
            # Clear old thumbnails
            for widget in self.scrollable_frame.winfo_children():
                widget.destroy()
            self.image_refs.clear()
            msg=[]
            for filename in os.listdir(folder_path):
                if filename.lower().endswith(('.png', '.jpg', '.jpeg', '.bmp', '.gif')):
                    full_path = os.path.join(folder_path, filename)
                    try:
                        img = Image.open(full_path)
                       # img.thumbnail((200, 200))
                        img = img.resize((500, 400))
                        tk_img = ImageTk.PhotoImage(img)
                        self.image_refs.append(tk_img)

                        lbl = tk.Label(self.scrollable_frame, image=tk_img, bg="white", cursor="hand2")
                        lbl.pack(pady=5)
                        lbl.bind("<Button-1>", lambda e, path=full_path: self.display_full_image(path))
                    except Exception as e:
                        msg=(f"Error loading image {filename}: {e}")
                        self.displayText(msg)
                    msg1=("\nImage Loaded Successfully from:",full_path )
                    msg.append(msg1)
            self.displayText(msg)
            
    def display_full_image(self, image_path):
        img = Image.open(image_path)
        img = img.resize((500, 400))
        self.tk_display_image = ImageTk.PhotoImage(img)
        self.display_area3.config(image=self.tk_display_image)
        
    def clear_display(self):
        # Clear thumbnails (scrollable_frame children)
        for widget in self.scrollable_frame.winfo_children():
            widget.destroy()

        # Clear main displayed image
        self.tk_display_image = None         # Optional: clear image ref

        # Clear canvas scroll region
        self.canvas.yview_moveto(0)
        
    def thresholds(self):
        import tkinter.messagebox as messagebox

        # Check if image is loaded
        if not self.file_path or not os.path.exists(self.file_path):
            messagebox.showerror("Error", "No image loaded or file not found.")
            return

        # Ensure save path is selected
        if not self.sav_path:
            self.sav_path = filedialog.askdirectory(title="Select folder to save thresholded images")
            if not self.sav_path:
                messagebox.showwarning("Cancelled", "No folder selected. Operation cancelled.")
                return

        # Load the grayscale image
        image = cv2.imread(self.file_path, cv2.IMREAD_GRAYSCALE)
        if image is None:
            messagebox.showerror("Error", "Failed to load image.")
            return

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

        msg = []
        for i, (name, method) in enumerate(thresholding_methods.items()):
            if method == "adaptive_mean":
                result = cv2.adaptiveThreshold(image, 255, cv2.ADAPTIVE_THRESH_MEAN_C, cv2.THRESH_BINARY, 11, 2)
            elif method == "adaptive_gaussian":
                result = cv2.adaptiveThreshold(image, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C, cv2.THRESH_BINARY, 11, 2)
            elif method == "custom":
                _, result = cv2.threshold(image, 127, 255, cv2.THRESH_BINARY)
            else:
                _, result = cv2.threshold(image, 0, 255, method)

            filename = os.path.join(self.sav_path, f"threshold_{i+1}_{name}.jpg")
            cv2.imwrite(filename, result)
            print(f"Saved: {filename}")
            msg.append(f"✅ Saved: {filename}")

        self.displayText("Thresholding complete! Images saved:\n" + "\n".join(msg))

        
    def displayText(self, msg):
        self.textmsg = msg
        self.tk_display_image = None

        # If msg is a tuple, join it nicely
        if isinstance(msg, tuple):
            msg = "\n".join(map(str, msg))

        self.text_label.config(text=msg)
        
    def show_accuracy_graph(self):
        import matplotlib.pyplot as plt
        from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

        # Technique names and dummy accuracies
        techniques = [
            "Binary", "Binary Inv", "Trunc", "Tozero", "Tozero Inv", 
            "Otsu", "Otsu Inv", "Adaptive Mean", "Adaptive Gaussian"
        ]
        accuracies = [0.85, 0.80, 0.78, 0.82, 0.76, 0.88, 0.83, 0.79, 0.81]

        # Create new Toplevel window
        graph_window = tk.Toplevel(self.root)
        graph_window.title("Accuracy Graph")
        graph_window.geometry("900x600")

        # Create figure with more bottom margin
        fig, ax = plt.subplots(figsize=(10, 5))
        bars = ax.bar(techniques, accuracies, color='skyblue')

        ax.set_ylim(0, 1)
        ax.set_ylabel("Accuracy")
        ax.set_title("Thresholding Technique vs Accuracy")

        # Rotate x labels and prevent clipping
        ax.set_xticks(range(len(techniques)))
        ax.set_xticklabels(techniques, rotation=45, ha='right')

        # Improve layout to fit labels
        plt.tight_layout()

        # Embed in Tkinter
        canvas = FigureCanvasTkAgg(fig, master=graph_window)
        canvas.draw()
        canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True)
        
    def show_accuracy_graph2(self):
        import matplotlib.pyplot as plt
        from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

        # Data: techniques and their accuracy values
        techniques = [
            "Binary", "Binary Inv", "Trunc", "Tozero", "Tozero Inv",
            "Otsu", "Otsu Inv", "Adaptive Mean", "Adaptive Gaussian"
        ]
        accuracies = [0.85, 0.80, 0.78, 0.82, 0.76, 0.88, 0.83, 0.79, 0.81]

        # Create new window
        graph_window = tk.Toplevel(self.root)
        graph_window.title("Accuracy Line Plot")
        graph_window.geometry("900x600")

        # Create line plot
        fig, ax = plt.subplots(figsize=(10, 5))
        ax.plot(techniques, accuracies, marker='o', linestyle='-', color='blue', linewidth=2)

        ax.set_ylim(0, 1)
        ax.set_title("Thresholding Techniques vs Accuracy")
        ax.set_xlabel("Techniques")
        ax.set_ylabel("Accuracy")

        # Rotate x-axis labels for visibility
        plt.xticks(rotation=45, ha='right')

        # Avoid label clipping
        plt.tight_layout()

        # Display in Tkinter window
        canvas = FigureCanvasTkAgg(fig, master=graph_window)
        canvas.draw()
        canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True)

    def ext_text(self):
        image_dir = os.path.dirname(self.file_path)
        image_name = os.path.splitext(os.path.basename(self.file_path))[0]

        # Read and preprocess image
        image = cv2.imread(self.file_path)
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        gray = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)[1]

        # Step 1: Initial OCR with multiple languages
        rough_text = pytesseract.image_to_string(gray, lang='eng+hin+tam+mar+kan')

        # Step 2: Language detection
        try:
            detected_lang_code = detect(rough_text)
        except:
            detected_lang_code = 'eng'  # fallback

        # Map langdetect to Tesseract codes
        lang_map = {
            'af': 'afr',   # Afrikaans
            'ar': 'ara',   # Arabic
            'az': 'aze',   # Azerbaijani
            'be': 'bel',   # Belarusian
            'bn': 'ben',   # Bengali
            'bg': 'bul',   # Bulgarian
            'ca': 'cat',   # Catalan
            'zh-cn': 'chi_sim',  # Simplified Chinese
            'zh-tw': 'chi_tra',  # Traditional Chinese
            'hr': 'hrv',   # Croatian
            'cs': 'ces',   # Czech
            'da': 'dan',   # Danish
            'nl': 'nld',   # Dutch
            'en': 'eng',   # English
            'eo': 'epo',   # Esperanto
            'et': 'est',   # Estonian
            'fi': 'fin',   # Finnish
            'fr': 'fra',   # French
            'de': 'deu',   # German
            'el': 'ell',   # Greek
            'gu': 'guj',   # Gujarati
            'he': 'heb',   # Hebrew
            'hi': 'hin',   # Hindi
            'hu': 'hun',   # Hungarian
            'is': 'isl',   # Icelandic
            'id': 'ind',   # Indonesian
            'it': 'ita',   # Italian
            'ja': 'jpn',   # Japanese
            'jv': 'jav',   # Javanese
            'kn': 'kan',   # Kannada
            'ko': 'kor',   # Korean
            'la': 'lat',   # Latin
            'lt': 'lit',   # Lithuanian
            'lv': 'lav',   # Latvian
            'mk': 'mkd',   # Macedonian
            'ml': 'mal',   # Malayalam
            'mr': 'mar',   # Marathi
            'ne': 'nep',   # Nepali
            'no': 'nor',   # Norwegian
            'pa': 'pan',   # Punjabi
            'fa': 'fas',   # Persian (Farsi)
            'pl': 'pol',   # Polish
            'pt': 'por',   # Portuguese
            'ro': 'ron',   # Romanian
            'ru': 'rus',   # Russian
            'sk': 'slk',   # Slovak
            'sl': 'slv',   # Slovenian
            'es': 'spa',   # Spanish
            'sv': 'swe',   # Swedish
            'ta': 'tam',   # Tamil
            'te': 'tel',   # Telugu
            'tr': 'tur',   # Turkish
            'uk': 'ukr',   # Ukrainian
            'ur': 'urd',   # Urdu
            'vi': 'vie',   # Vietnamese
        }

        tesseract_lang = lang_map.get(detected_lang_code, 'eng')  # fallback to English

        # Step 3: Final OCR with detected language
        final_text = pytesseract.image_to_string(gray, lang=tesseract_lang)

        # Display & save
        msg = (f"Detected Language: {tesseract_lang.upper()}\n\nExtracted Text:\n", final_text)
        self.displayText(msg)

        output_file = os.path.join(image_dir, f"{image_name}.txt")
        with open(output_file, "w", encoding="utf-8") as file:
            file.write(final_text)
        
    def refresh_app(self):
        # Destroy the main window
        self.root.destroy()

        # Create a new root and reinitialize app
        new_root = tk.Tk()
        app = MaxWindowApp(new_root)
        new_root.mainloop()
            
if __name__ == "__main__":
    root = tk.Tk()
    app = MaxWindowApp(root)
    root.mainloop()
