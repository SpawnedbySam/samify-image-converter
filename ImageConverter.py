import tkinter as tk
from tkinter import filedialog, messagebox
from PIL import Image, ImageTk
import customtkinter as ctk
import os
import time
import io
import subprocess
import sys

ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("dark-blue")

root = ctk.CTk()
root.title("Samify Image Converter")
root.resizable(False, False)

VERSION = "1.02"

Swidth = root.winfo_screenwidth()
Sheight = root.winfo_screenheight()

Wwidth = 720
Wheight = 360

x = (Swidth - Wwidth) // 2
y = (Sheight - Wheight) // 2

root.geometry(f"{Wwidth}x{Wheight}+{x}+{y}")
root.iconbitmap(r"F:\Py Projects\Py1\AppIco4.ico")

top_bar = ctk.CTkFrame(root, height=32, fg_color="#1a1a1a", corner_radius=0)
top_bar.pack(side="top", fill="x")

btn_style = {
    "width": 70,
    "height": 24,
    "corner_radius": 0,
    "fg_color": "#2b2b2b",
    "hover_color": "#3a3a3a",
    "text_color": "#e6e6e6"
}

img = None
img_tk = None
image_id = None
scale = 1.0

MIN_ZOOM = 0.2
MAX_ZOOM = 5.0


def estimate_size():
    global img

    if img is None:
        est_size_label.configure(text="Estimated Size: —")
        return

    fmt = format_var.get().upper()
    quality = int(quality_slider.get())

    buffer = io.BytesIO()

    try:
        temp_img = img.copy()

        if fmt == "JPEG":
            temp_img = temp_img.convert("RGB")

        if fmt in ["JPEG", "WEBP"]:
            temp_img.save(buffer, fmt, quality=quality)
        else:
            temp_img.save(buffer, fmt)

        size_kb = len(buffer.getvalue()) / 1024
        est_size_label.configure(text=f"Estimated Size: {size_kb:.2f} KB")

    except Exception:
        est_size_label.configure(text="Estimated Size: Error")


def update_quality(value):
    quality_label.configure(text=f"Quality: {int(float(value))}")
    estimate_size()


def on_format_change(choice):
    estimate_size()


def open_image():
    global img, img_tk, image_id, scale

    file_path = filedialog.askopenfilename(
        filetypes=[
            ("All Image Files",
             "*.png *.jpg *.jpeg *.bmp *.gif *.webp *.tiff *.tif *.ico *.ppm *.pgm *.pbm *.heic *.heif *.avif"),
            ("All files", "*.*")
        ]
    )

    if not file_path:
        return

    try:
        img = Image.open(file_path)
        img.load()
    except Exception as e:
        messagebox.showerror("Error", f"{e}\n\nThat's not an image, silly! :D")
        return

    scale = 1.0

    display_img = img.resize((img.size[0], img.size[1]))
    img_tk = ImageTk.PhotoImage(display_img)

    if image_id is None:
        image_id = canvas.create_image(0, 0, anchor="nw", image=img_tk)
    else:
        canvas.itemconfig(image_id, image=img_tk)

    canvas.image = img_tk

    overlay.place(x=330, y=5)

    filetype = file_path.split(".")[-1].upper()
    filesize = f"{os.path.getsize(file_path) / 1024:.2f} KB"
    res = f"{img.size[0]} x {img.size[1]}"
    filename = os.path.basename(file_path)
    datemodded = time.ctime(os.path.getmtime(file_path))

    p0.configure(text=f"File Name: {filename}")
    p1.configure(text=f"File Type: {filetype}")
    p2.configure(text=f"File Size: {filesize}")
    p3.configure(text=f"Resolution: {res}")
    p4.configure(text=f"Date Modified: {datemodded}")

    estimate_size()


def clear_image():
    global img, img_tk, image_id, scale

    if image_id is not None:
        canvas.delete(image_id)

    image_id = None
    img = None
    img_tk = None
    scale = 1.0

    overlay.place_forget()

    p0.configure(text="File Name: ")
    p1.configure(text="File Type: ")
    p2.configure(text="File Size: ")
    p3.configure(text="Resolution: ")
    p4.configure(text="Date Modified: ")

    est_size_label.configure(text="Estimated Size: —")


def show_about():
    messagebox.showinfo(
        "About",
        f"Samify Image Converter\nVersion {VERSION}\n\nHappy converting!"
    )


file_btn = ctk.CTkButton(top_bar, text="Open file", command=open_image, **btn_style)
file_btn.pack(side="left", padx=3, pady=3)

about_btn = ctk.CTkButton(top_bar, text="About", command=show_about, **btn_style)
about_btn.pack(side="right", padx=3, pady=3)

main_frame = ctk.CTkFrame(root)
main_frame.pack(fill="both", expand=True)

left_frame = ctk.CTkFrame(main_frame, width=360)
left_frame.pack(side="left", fill="both", expand=True)
left_frame.pack_propagate(False)

canvas = tk.Canvas(left_frame, bg="#121212", highlightthickness=0)
canvas.pack(fill="both", expand=True)

overlay = ctk.CTkFrame(left_frame, fg_color="transparent")
overlay.place(x=330, y=5)
overlay.place_forget()

clear_canvas_btn = ctk.CTkButton(
    overlay,
    text="❌",
    command=clear_image,
    width=24,
    height=24,
    corner_radius=0,
    fg_color="#2b2b2b",
    hover_color="#3a3a3a",
    text_color="#e6e6e6"
)
clear_canvas_btn.pack()


def start_pan(event):
    canvas.scan_mark(event.x, event.y)


def do_pan(event):
    canvas.scan_dragto(event.x, event.y, gain=1)


canvas.bind("<ButtonPress-1>", start_pan)
canvas.bind("<B1-Motion>", do_pan)


def zoom(event):
    global img, img_tk, scale, image_id

    if img is None:
        return

    if event.delta > 0:
        scale *= 1.1
    else:
        scale *= 0.9

    if scale < MIN_ZOOM:
        scale = MIN_ZOOM
    if scale > MAX_ZOOM:
        scale = MAX_ZOOM

    w, h = img.size
    new_size = (int(w * scale), int(h * scale))

    resized = img.resize(new_size)
    img_tk = ImageTk.PhotoImage(resized)

    canvas.itemconfig(image_id, image=img_tk)
    canvas.image = img_tk


canvas.bind("<MouseWheel>", zoom)

right_frame = ctk.CTkFrame(main_frame, width=360, fg_color="#272727")
right_frame.pack(side="right", fill="y")
right_frame.pack_propagate(False)

meta_container = ctk.CTkFrame(right_frame, fg_color="transparent")
meta_container.pack(fill="x", padx=10, pady=10)

TITLE_FONT = ctk.CTkFont(family="Arial", size=14, weight="bold")
BODY_FONT = ctk.CTkFont(family="Arial", size=12)

title = ctk.CTkLabel(meta_container, text="Metadata:", font=TITLE_FONT, text_color="#e6e6e6", anchor="w")
title.pack(fill="x", pady=(0, 8))

filename = ""
filetype = ""
filesize = ""
res = ""
datemodded = ""

p0 = ctk.CTkLabel(meta_container, text="File Name: ", font=BODY_FONT, text_color="#838383", anchor="w", height=18)
p1 = ctk.CTkLabel(meta_container, text="File Type: ", font=BODY_FONT, text_color="#838383", anchor="w", height=18)
p2 = ctk.CTkLabel(meta_container, text="File Size: ", font=BODY_FONT, text_color="#838383", anchor="w", height=18)
p3 = ctk.CTkLabel(meta_container, text="Resolution: ", font=BODY_FONT, text_color="#838383", anchor="w", height=18)
p4 = ctk.CTkLabel(meta_container, text="Date Modified: ", font=BODY_FONT, text_color="#838383", anchor="w", height=18)

p0.pack(fill="x")
p1.pack(fill="x")
p2.pack(fill="x")
p3.pack(fill="x")
p4.pack(fill="x", pady=(0, 15))

convert_section = ctk.CTkFrame(meta_container, fg_color="transparent")
convert_section.pack(fill="x", pady=(5, 0))

title2 = ctk.CTkLabel(convert_section, text="Convert File", font=TITLE_FONT, text_color="#e6e6e6", anchor="w")
title2.pack(fill="x", pady=(0, 8))

format_row = ctk.CTkFrame(convert_section, fg_color="transparent")
format_row.pack(fill="x")

FORMATS = ["PNG", "JPEG", "BMP", "GIF", "WEBP", "TIFF"]
format_var = ctk.StringVar(value="PNG")

format_label = ctk.CTkLabel(format_row, text="Format:", text_color="#888", anchor="w")
format_label.pack(side="left")

format_dropdown = ctk.CTkOptionMenu(
    format_row,
    values=FORMATS,
    variable=format_var,
    width=140,
    corner_radius=0,
    fg_color="#2b2b2b",
    button_color="#3a3a3a",
    button_hover_color="#4a4a4a",
    command=on_format_change
)
format_dropdown.pack(side="right")

quality_label = ctk.CTkLabel(convert_section, text="Quality: 90", text_color="#888", anchor="w")
quality_label.pack(fill="x")

quality_slider = ctk.CTkSlider(convert_section, from_=1, to=100, number_of_steps=99, corner_radius=0)
quality_slider.set(90)
quality_slider.pack(fill="x", pady=(0, 0))
quality_slider.configure(command=update_quality)

est_size_label = ctk.CTkLabel(convert_section, text="Estimated Size: —", text_color="#888", anchor="w")
est_size_label.pack(fill="x", pady=(0, 0))

def open_folder(path):
    if sys.platform == "win32":
        os.startfile(path)
    elif sys.platform == "darwin":
        subprocess.run(["open", path])
    else:
        subprocess.run(["xdg-open", path])


def convert():
    global img

    if img is None:
        messagebox.showwarning("No Image", "Please open an image first.")
        return

    save_path = filedialog.asksaveasfilename(
        defaultextension=f".{format_var.get().lower()}",
        filetypes=[
            (f"{format_var.get()} file", f"*.{format_var.get().lower()}"),
            ("All files", "*.*")
        ]
    )

    if not save_path:
        return

    try:
        fmt = format_var.get().upper()
        quality = int(quality_slider.get())

        temp_img = img.copy()

        # JPEG requires RGB
        if fmt == "JPEG":
            temp_img = temp_img.convert("RGB")

        # Save with options
        if fmt in ["JPEG", "WEBP"]:
            temp_img.save(save_path, fmt, quality=quality)
        else:
            temp_img.save(save_path, fmt)

        folder = os.path.dirname(save_path)
        messagebox.showinfo("Success", "Image converted successfully :D")
        open_folder(folder)


    except Exception as e:
        messagebox.showerror("Error", f"Conversion failed:\n{e}")




export_btn = ctk.CTkButton(convert_section, text="Convert & Export", command=convert, **btn_style)
export_btn.pack(side="right", padx=3, pady=0)

root.mainloop()