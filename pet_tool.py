import tkinter as tk
from tkinter import colorchooser, messagebox
import random
import json
import os

# ── Pet data ────────────────────────────────────────────────────────────────

PETS_FILE = "pets.json"

def load_pets():
    if os.path.exists(PETS_FILE):
        with open(PETS_FILE, "r") as f:
            return json.load(f)
    return []

def save_pets(pets):
    with open(PETS_FILE, "w") as f:
        json.dump(pets, f, indent=2)

# ── Animation frames (ASCII art) ─────────────────────────────────────────────

FRAMES = {
    "idle": [
        "(=^.^=)",
        "(=^-^=)",
        "(=^.^=)",
        "(=^_^=)",
    ],
    "walk": [
        "ฅ(=^.^=)ฅ",
        "ฅ(=^-^=)ฅ",
        "ฅ(=^.^=)ฅ",
        "ฅ(=^_^=)ฅ",
    ],
    "happy": [
        "(=^ω^=)ﾉ",
        "(=^▽^=)ﾉ",
        "(=^ω^=)ﾉ",
        "(=^▽^=)ﾉ",
    ],
}

# ── Desktop pet window ───────────────────────────────────────────────────────

class DesktopPet:
    def __init__(self, root, name="Pixel", color="#FF9999", animation="idle"):
        self.root = root
        self.name = name
        self.color = color
        self.animation = animation
        self.frame_index = 0
        self.dx = random.choice([-4, -2, 2, 4])
        self.dy = 0

        self.root.title(f"Pet: {self.name}")
        self.root.overrideredirect(True)          # borderless window
        self.root.wm_attributes("-topmost", True) # always on top
        self.root.configure(bg=self.color)

        # Start in a random position
        sw, sh = root.winfo_screenwidth(), root.winfo_screenheight()
        x, y = random.randint(0, sw - 120), random.randint(sh // 2, sh - 80)
        self.root.geometry(f"120x60+{x}+{y}")

        self.label = tk.Label(
            root, text=self.name, font=("Courier", 10, "bold"),
            bg=self.color, fg="white"
        )
        self.label.pack()

        self.pet_label = tk.Label(
            root, text=FRAMES[self.animation][0],
            font=("Courier", 14), bg=self.color, fg="white"
        )
        self.pet_label.pack()

        # Right-click context menu
        self.menu = tk.Menu(root, tearoff=0)
        self.menu.add_command(label="Make Happy", command=self.make_happy)
        self.menu.add_separator()
        self.menu.add_command(label="Close", command=root.destroy)
        self.root.bind("<Button-3>", self._show_menu)

        # Dragging support
        self.root.bind("<Button-1>", self._start_drag)
        self.root.bind("<B1-Motion>", self._do_drag)

        self._animate()

    # ── Helpers ──────────────────────────────────────────────────────────────

    def _animate(self):
        frames = FRAMES[self.animation]
        self.pet_label.config(text=frames[self.frame_index % len(frames)])
        self.frame_index += 1

        # Simple bounce walk
        x = self.root.winfo_x() + self.dx
        sw = self.root.winfo_screenwidth()
        if x < 0 or x > sw - 120:
            self.dx *= -1
        self.root.geometry(f"+{x}+{self.root.winfo_y()}")

        self.root.after(300, self._animate)

    def make_happy(self):
        prev = self.animation
        self.animation = "happy"
        self.root.after(3000, lambda: setattr(self, "animation", prev))

    def _show_menu(self, event):
        self.menu.tk_popup(event.x_root, event.y_root)

    def _start_drag(self, event):
        self._drag_x = event.x
        self._drag_y = event.y

    def _do_drag(self, event):
        x = self.root.winfo_x() + event.x - self._drag_x
        y = self.root.winfo_y() + event.y - self._drag_y
        self.root.geometry(f"+{x}+{y}")

# ── Creator / launcher UI ────────────────────────────────────────────────────

class PetCreator:
    def __init__(self, root):
        self.root = root
        self.root.title("🐾 Pet Tool")
        self.root.resizable(False, False)
        self.color = "#FF9999"
        self.pets = load_pets()

        self._build_ui()

    def _build_ui(self):
        pad = dict(padx=10, pady=6)

        tk.Label(self.root, text="🐾 Pet Tool", font=("Helvetica", 16, "bold")).pack(**pad)

        # Name
        name_frame = tk.Frame(self.root)
        name_frame.pack(fill="x", **pad)
        tk.Label(name_frame, text="Pet name:").pack(side="left")
        self.name_var = tk.StringVar(value="Pixel")
        tk.Entry(name_frame, textvariable=self.name_var, width=20).pack(side="left", padx=5)

        # Animation
        anim_frame = tk.Frame(self.root)
        anim_frame.pack(fill="x", **pad)
        tk.Label(anim_frame, text="Animation:").pack(side="left")
        self.anim_var = tk.StringVar(value="walk")
        for anim in FRAMES:
            tk.Radiobutton(
                anim_frame, text=anim.capitalize(),
                variable=self.anim_var, value=anim
            ).pack(side="left")

        # Color picker
        color_frame = tk.Frame(self.root)
        color_frame.pack(fill="x", **pad)
        tk.Label(color_frame, text="Pet color:").pack(side="left")
        self.color_btn = tk.Button(
            color_frame, bg=self.color, width=4,
            command=self._pick_color
        )
        self.color_btn.pack(side="left", padx=5)

        # Buttons
        btn_frame = tk.Frame(self.root)
        btn_frame.pack(**pad)
        tk.Button(btn_frame, text="Launch Pet!", command=self._launch).pack(side="left", padx=5)
        tk.Button(btn_frame, text="Save Pet",   command=self._save).pack(side="left", padx=5)
        tk.Button(btn_frame, text="Load Saved", command=self._load_menu).pack(side="left", padx=5)

        # Saved pets list
        self.list_frame = tk.LabelFrame(self.root, text="Saved Pets")
        self.list_frame.pack(fill="both", expand=True, **pad)
        self._refresh_list()

    # ── Actions ──────────────────────────────────────────────────────────────

    def _pick_color(self):
        result = colorchooser.askcolor(color=self.color, title="Pick a pet color")
        if result[1]:
            self.color = result[1]
            self.color_btn.config(bg=self.color)

    def _launch(self):
        win = tk.Toplevel(self.root)
        DesktopPet(win, self.name_var.get(), self.color, self.anim_var.get())

    def _save(self):
        pet = {"name": self.name_var.get(), "color": self.color, "animation": self.anim_var.get()}
        self.pets = [p for p in self.pets if p["name"] != pet["name"]]
        self.pets.append(pet)
        save_pets(self.pets)
        self._refresh_list()
        messagebox.showinfo("Saved", f"Pet '{pet['name']}' saved!")

    def _load_menu(self):
        if not self.pets:
            messagebox.showinfo("No pets", "No saved pets found.")
            return
        # Load the first saved pet for simplicity
        pet = self.pets[0]
        self.name_var.set(pet["name"])
        self.color = pet["color"]
        self.color_btn.config(bg=self.color)
        self.anim_var.set(pet["animation"])

    def _refresh_list(self):
        for w in self.list_frame.winfo_children():
            w.destroy()
        if not self.pets:
            tk.Label(self.list_frame, text="(no saved pets)").pack()
        for pet in self.pets:
            row = tk.Frame(self.list_frame)
            row.pack(fill="x", padx=4, pady=2)
            tk.Label(row, text=f"{pet['name']} [{pet['animation']}]", width=25, anchor="w").pack(side="left")
            tk.Button(
                row, text="Launch",
                command=lambda p=pet: self._launch_pet(p)
            ).pack(side="left", padx=2)
            tk.Button(
                row, text="Delete",
                command=lambda p=pet: self._delete(p)
            ).pack(side="left")

    def _launch_pet(self, pet):
        win = tk.Toplevel(self.root)
        DesktopPet(win, pet["name"], pet["color"], pet["animation"])

    def _delete(self, pet):
        self.pets = [p for p in self.pets if p["name"] != pet["name"]]
        save_pets(self.pets)
        self._refresh_list()

# ── Entry point ──────────────────────────────────────────────────────────────

if __name__ == "__main__":
    root = tk.Tk()
    PetCreator(root)
    root.mainloop()
