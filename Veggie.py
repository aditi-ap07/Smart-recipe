import tkinter as tk
from tkinter import filedialog, messagebox, ttk
from PIL import Image, ImageTk
import cv2
from roboflow import Roboflow
import google.generativeai as genai

API_KEY = "ewgSFz8y8RMz4n5sH8pv"
MODEL_NAME = "vegetables-detection-7datx"  
VERSION_NUMBER = 1 

rf = Roboflow(api_key=API_KEY)
project = rf.workspace().project(MODEL_NAME)
model = project.version(VERSION_NUMBER).model


genai.configure(api_key="AIzaSyBNsLe8ZBCxardKpxK8Am1o5JTX13GI7j4")  
genai_model = genai.GenerativeModel("gemini-1.5-flash")

# Class Mapping
class_mapping = {
    "0": "apple",
    "1": "beans",
    "2": "beetroot",
    "3": "bell_pepper",
    "4": "cabbage",
    "5": "carrot",
    "6": "cucumber",
    "7": "egg",
    "8": "eggplant",
    "9": "garlic",
    "10": "grape",
    "11": "lemon",
    "12": "mango",
    "13": "napa_cabbage",
    "14": "onion",
    "15": "orange",
    "16": "peach",
    "17": "pepper",
    "18": "potato",
    "19": "radish",
    "20": "sapota",
    "21": "tomato",
    "22": "turnip",
    "23": "zucchini"
}

class MultiScreenApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Vegetable Detection and Recipe Generator")

       
        self.frames = {}
        self.image_paths = []  
        self.detected_images = []  
        self.detected_objects = []  

        for F in (StartScreen, DetectionScreen, RecipeScreen):
            frame = F(self.root, self)
            self.frames[F] = frame
            frame.grid(row=0, column=0, sticky="nsew")

        self.show_frame(StartScreen)

    def show_frame(self, frame_class):
        frame = self.frames[frame_class]
        frame.tkraise()


class StartScreen(tk.Frame):
    def __init__(self, parent, controller):
        tk.Frame.__init__(self, parent)
        self.controller = controller

        label = tk.Label(self, text="Upload Images for Object Detection", font=("Helvetica", 16))
        label.pack(pady=20)

        self.image_frame = tk.Frame(self)
        self.image_frame.pack(fill=tk.BOTH, expand=True)

        upload_button = tk.Button(self, text="Upload Images", command=self.upload_images, font=("Helvetica", 14))
        upload_button.pack(pady=10)

        detect_button = tk.Button(self, text="Run Object Detection", command=self.run_detection, font=("Helvetica", 14))
        detect_button.pack(pady=10)

        next_button = tk.Button(self, text="Next", command=lambda: controller.show_frame(DetectionScreen), font=("Helvetica", 14))
        next_button.pack(pady=10)

    def upload_images(self):
        file_paths = filedialog.askopenfilenames(filetypes=[("Image Files", "*.jpg;*.jpeg;*.png")])
        if file_paths:
            self.controller.image_paths = list(file_paths)
            self.display_images(file_paths)
            messagebox.showinfo("Success", f"{len(file_paths)} images uploaded successfully.")

    def display_images(self, file_paths):
        
        for widget in self.image_frame.winfo_children():
            widget.destroy()

        for file_path in file_paths:
            pil_image = Image.open(file_path)
            pil_image.thumbnail((200, 200))
            tk_image = ImageTk.PhotoImage(pil_image)

            label = tk.Label(self.image_frame, image=tk_image)
            label.image = tk_image  
            label.pack(side=tk.LEFT, padx=10, pady=10)

    def run_detection(self):
        if not self.controller.image_paths:
            messagebox.showerror("Error", "No images uploaded.")
            return

        detected_items = set()

        for image_path in self.controller.image_paths:
            predictions = model.predict(image_path, confidence=40, overlap=30).json()

            image = cv2.imread(image_path)
            for prediction in predictions["predictions"]:
                x1 = int(prediction["x"] - prediction["width"] / 2)
                y1 = int(prediction["y"] - prediction["height"] / 2)
                x2 = int(prediction["x"] + prediction["width"] / 2)
                y2 = int(prediction["y"] + prediction["height"] / 2)

                numeric_class = prediction["class"]
                label = class_mapping.get(numeric_class, numeric_class)
                detected_items.add(label)

                cv2.rectangle(image, (x1, y1), (x2, y2), (0, 255, 0), 2)
                cv2.putText(image, label, (x1, y1 - 10), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 0), 2)

            image = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
            pil_image = Image.fromarray(image)
            pil_image.thumbnail((500, 400))
            self.controller.detected_images.append(pil_image)

        self.controller.detected_objects = list(detected_items)
        messagebox.showinfo("Success", "Object detection completed.")


class DetectionScreen(tk.Frame):
    def __init__(self, parent, controller):
        tk.Frame.__init__(self, parent)
        self.controller = controller

        label = tk.Label(self, text="Object Detection Output", font=("Helvetica", 16))
        label.pack(pady=20)

        self.canvas_frame = tk.Frame(self)
        self.canvas_frame.pack(fill=tk.BOTH, expand=True)

        display_button = tk.Button(self, text="Display Detected Images", command=self.display_detected_images, font=("Helvetica", 14))
        display_button.pack(pady=10)

        next_button = tk.Button(self, text="Next", command=lambda: controller.show_frame(RecipeScreen), font=("Helvetica", 14))
        next_button.pack(pady=10)

    def display_detected_images(self):
       
        for widget in self.canvas_frame.winfo_children():
            widget.destroy()

        canvas = tk.Canvas(self.canvas_frame)
        scrollbar = ttk.Scrollbar(self.canvas_frame, orient="vertical", command=canvas.yview)
        scrollable_frame = tk.Frame(canvas)

        scrollable_frame.bind(
            "<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )

        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)

        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        for pil_image in self.controller.detected_images:
            tk_image = ImageTk.PhotoImage(pil_image)
            label = tk.Label(scrollable_frame, image=tk_image)
            label.image = tk_image 
            label.pack(padx=10, pady=10)


class RecipeScreen(tk.Frame):
    def __init__(self, parent, controller):
        tk.Frame.__init__(self, parent)
        self.controller = controller

        label = tk.Label(self, text="Generated Recipe", font=("Helvetica", 16))
        label.pack(pady=20)

        self.text = tk.Text(self, wrap=tk.WORD, font=("Helvetica", 12), width=60, height=20)
        self.text.pack(pady=20)

        generate_button = tk.Button(self, text="Generate Recipe", command=self.generate_recipe, font=("Helvetica", 14))
        generate_button.pack(pady=10)

    def generate_recipe(self):
        if not self.controller.detected_objects:
            messagebox.showerror("Error", "No detected objects to generate a recipe.")
            return

        ingredients = ", ".join(self.controller.detected_objects)
        prompt = f"Generate 3 recipes using the following ingredients: {ingredients}."

        response = genai_model.generate_content(prompt)
        recipe = response.text

        self.text.delete(1.0, tk.END)
        self.text.insert(tk.END, recipe)


if __name__ == "__main__":
    root = tk.Tk()
    app = MultiScreenApp(root)
    root.mainloop()