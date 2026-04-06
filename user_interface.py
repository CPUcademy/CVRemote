from setup import *
from PIL import Image
import sys


class CVRemoteUI:
    def __init__(self, root: ctk.CTk, on_start, on_stop):
        self._root = root
        self._on_start = on_start
        self._on_stop = on_stop
        self._build()

    def _build(self):
        r = self._root
        r.grid_columnconfigure(0, weight=0, minsize=300)
        r.grid_columnconfigure(1, weight=1, minsize=680)
        r.grid_rowconfigure(0, weight=1)
        r.grid_rowconfigure(1, weight=0)

        CVRemoteUI._build_left_panel(r)
        CVRemoteUI._build_right_panel(r)
        self._build_bottom_bar(r)

    @staticmethod
    def _build_left_panel(root):
        left = ctk.CTkFrame(root, fg_color=THEME["panel"], corner_radius=0)
        left.grid(row=0, column=0, rowspan=2, sticky="nsew", padx=(0, 1))
        left.grid_rowconfigure(0, weight=1)
        left.grid_rowconfigure(1, weight=0)

        logo_frame = ctk.CTkFrame(left, fg_color="transparent")
        logo_frame.grid(row=0, column=0, sticky="nsew")
        logo_frame.grid_columnconfigure(0, weight=1)
        logo_frame.grid_rowconfigure(0, weight=1)

        logo_lbl = ctk.CTkLabel(logo_frame, image=CVRemoteUI._make_logo(260), text="")
        logo_lbl.grid(row=0, column=0, pady=(50, 8), padx=20)
        ctk.CTkLabel(logo_frame, text="CVRemote", text_color=THEME["text_dim"],
                     font=ctk.CTkFont(family="Georgia", size=13, slant="italic"), ).grid(row=1, column=0, pady=(0, 50))

    @staticmethod
    def _build_right_panel(root):
        right = ctk.CTkFrame(root, fg_color=THEME["bg"], corner_radius=0)
        right.grid(row=0, column=1, sticky="nsew")
        right.grid_columnconfigure(0, weight=1)
        right.grid_rowconfigure(2, weight=1)

        hdr = ctk.CTkFrame(right, fg_color="transparent")
        hdr.grid(row=0, column=0, sticky="ew", padx=36, pady=(36, 0))
        ctk.CTkLabel(hdr, text="MANUAL", font=ctk.CTkFont(family="Courier", size=11, weight="bold"),
                     text_color=THEME["accent"], ).pack(side="left")
        ctk.CTkFrame(right, fg_color=THEME["accent"], height=2, corner_radius=0).grid(row=1, column=0, sticky="ew",  padx=36, pady=(6, 0))
        manual_box = ctk.CTkTextbox(right, fg_color=THEME["panel"], text_color=THEME["text"], font=ctk.CTkFont(family="Courier", size=12),
                                    corner_radius=8, scrollbar_button_color=THEME["muted"], scrollbar_button_hover_color=THEME["accent"],
                                    border_width=1, border_color=THEME["border"], wrap="word",)

        manual_box.grid(row=2, column=0, sticky="nsew", padx=36, pady=(10, 0))
        manual_box.insert("end", MANUAL)
        manual_box.configure(state="disabled")

    def _build_bottom_bar(self, root):
        bottom = ctk.CTkFrame(root, fg_color=THEME["panel"], corner_radius=0, height=120)
        bottom.grid(row=1, column=1, sticky="ew", pady=(10, 0))
        bottom.grid_columnconfigure(0, weight=1)
        bottom.grid_propagate(False)
        status_row = ctk.CTkFrame(bottom, fg_color="transparent")
        status_row.pack(pady=(18, 2))

        self._dot = ctk.CTkLabel(status_row, text="●", font=ctk.CTkFont(size=14), text_color=THEME["muted"])
        self._dot.pack(side="left", padx=(0, 6))
        self._status_lbl = ctk.CTkLabel(status_row, text="Idle - camera inactive", font=ctk.CTkFont(family="Courier", size=12), text_color=THEME["text_dim"],)
        self._status_lbl.pack(side="left")
        btn_row = ctk.CTkFrame(bottom, fg_color="transparent")
        btn_row.pack(pady=(8, 18))

        self._start_btn = ctk.CTkButton(btn_row, text="▶  START", width=160, height=40, corner_radius=6, fg_color=THEME["accent"],
                                        hover_color=THEME["accent_hover"], text_color=THEME["text"], text_color_disabled=THEME["accent_disabled"],
                                        font=ctk.CTkFont(family="Courier", size=13, weight="bold"), command=self._on_start, )
        self._start_btn.pack(side="left", padx=(0, 16))
        self._stop_btn = ctk.CTkButton(btn_row, text="■  STOP", width=160, height=40, corner_radius=6, fg_color=THEME["panel"],
                                       hover_color=THEME["stop_hover"], border_width=1, border_color=THEME["danger"], text_color=THEME["danger"],
                                       font=ctk.CTkFont(family="Courier", size=13, weight="bold"), state="disabled", command=self._on_stop, )
        self._stop_btn.pack(side="left")

    @staticmethod
    def _make_logo(size=260):
        base_dir = getattr(sys, "_MEIPASS", os.path.dirname(os.path.abspath(__file__)))
        logo_path = os.path.join(base_dir, "CVRemote_logo.png")
        img = Image.open(logo_path).convert("RGBA")
        img = img.resize((size, size), Image.LANCZOS)
        return ctk.CTkImage(light_image=img, dark_image=img, size=(size, size))

    def set_status(self, text: str, color: str):
        self._dot.configure(text_color=color)
        self._status_lbl.configure(text=text, text_color=color)

    def set_buttons(self, *, start_enabled: bool):
        self._start_btn.configure(state="normal" if start_enabled else "disabled")
        self._stop_btn.configure(state="disabled" if start_enabled else "normal")