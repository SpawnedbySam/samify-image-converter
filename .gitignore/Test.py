from PIL import Image
import tkinter as tk
from tkinter import filedialog

root = tk.Tk()
root.withdraw()  # hides the empty main window

file_path = filedialog.askopenfilename()
img = Image.open(file_path)

print(img)