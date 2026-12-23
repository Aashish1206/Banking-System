"""Modern-minimalist tkinter desktop UI for the Banking System.

Uses only Python's standard library (tkinter and ttk).
"""

import tkinter as tk
from tkinter import font as tkfont
from tkinter import messagebox, ttk

from bank_core import BankAccount, BankSystem


# Color Palette — Light Card Layout on Soft Slate Background
COLORS = {
    "bg": "#F1F5F9",             # Soft slate off-white window background
    "surface": "#FFFFFF",        # Pure white card surface
    "surface_alt": "#F8FAFC",    # Subtle secondary surface / table stripe
    "border": "#E2E8F0",         # Crisp light card border
    "border_strong": "#CBD5E1",  # Input border
    "text": "#0F172A",           # Deep slate primary text
    "text_muted": "#64748B",     # Secondary label text
    "text_subtle": "#94A3B8",    # Placeholder / hint text
    "primary": "#2563EB",        # Cobalt primary accent
    "primary_hover": "#1D4ED8",  # Darker cobalt hover
    "primary_soft": "#EFF6FF",   # Soft blue tint
    "primary_border": "#BFDBFE", # Soft blue border
    "success": "#059669",        # Emerald positive text
    "success_bg": "#ECFDF5",     # Soft green banner background
    "success_border": "#A7F3D0", # Soft green banner border
    "success_text": "#065F46",   # Dark green banner text
    "danger": "#DC2626",         # Red negative text
    "danger_bg": "#FEF2F2",      # Soft red banner background
    "danger_border": "#FECACA",  # Soft red banner border
    "danger_text": "#991B1B",    # Dark red banner text
    "secondary_bg": "#F8FAFC",   # Neutral button fill
    "secondary_hover": "#E2E8F0",
    "nav_active_bg": "#0F172A",  # Dark monochrome active tab pill
    "nav_active_fg": "#FFFFFF",
}


class StyledInput(tk.Frame):
    """Flat, padded Entry widget wrapped in a crisp bordered container."""

    def __init__(
        self,
        parent,
        fonts: dict,
        prefix: str = "",
        is_pin: bool = False,
        placeholder: str = "",
        **kwargs,
    ):
        super().__init__(
            parent,
            bg=COLORS["surface"],
            highlightthickness=1,
            highlightbackground=COLORS["border_strong"],
            highlightcolor=COLORS["primary"],
        )
        self._fonts = fonts
        self._is_pin = is_pin
        self._hidden = is_pin
        self._placeholder = placeholder
        self._showing_placeholder = False

        inner = tk.Frame(self, bg=COLORS["surface"])
        inner.pack(fill="x", expand=True, padx=12, pady=8)

        if prefix:
            tk.Label(
                inner,
                text=prefix,
                font=fonts["body_bold"],
                bg=COLORS["surface"],
                fg=COLORS["text_muted"],
            ).pack(side="left", padx=(0, 6))

        self.var = tk.StringVar()
        self.entry = tk.Entry(
            inner,
            textvariable=self.var,
            font=fonts["body"],
            bg=COLORS["surface"],
            fg=COLORS["text"],
            insertbackground=COLORS["primary"],
            relief="flat",
            bd=0,
            highlightthickness=0,
            show="•" if is_pin else "",
            **kwargs,
        )
        self.entry.pack(side="left", fill="x", expand=True)

        if is_pin:
            self._toggle_btn = tk.Label(
                inner,
                text="Show",
                font=fonts["small_bold"],
                bg=COLORS["surface"],
                fg=COLORS["text_muted"],
                cursor="hand2",
            )
            self._toggle_btn.pack(side="right", padx=(8, 0))
            self._toggle_btn.bind("<Button-1>", lambda _e: self._toggle_visibility())

        self.entry.bind("<FocusIn>", self._on_focus_in)
        self.entry.bind("<FocusOut>", self._on_focus_out)

        if placeholder:
            self._show_placeholder()

    def _toggle_visibility(self) -> None:
        if self._showing_placeholder:
            return
        self._hidden = not self._hidden
        self.entry.config(show="•" if self._hidden else "")
        self._toggle_btn.config(text="Show" if self._hidden else "Hide")

    def _show_placeholder(self) -> None:
        if not self.var.get():
            self._showing_placeholder = True
            self.entry.config(fg=COLORS["text_subtle"], show="")
            self.var.set(self._placeholder)

    def _hide_placeholder(self) -> None:
        if self._showing_placeholder:
            self._showing_placeholder = False
            self.var.set("")
            self.entry.config(
                fg=COLORS["text"],
                show="•" if (self._is_pin and self._hidden) else "",
            )

    def _on_focus_in(self, _event) -> None:
        self.config(highlightbackground=COLORS["primary"])
        self._hide_placeholder()

    def _on_focus_out(self, _event) -> None:
        self.config(highlightbackground=COLORS["border_strong"])
        if self._placeholder and not self.var.get():
            self._show_placeholder()

    def get(self) -> str:
        """Return the real input value (ignoring placeholder text)."""
        if self._showing_placeholder:
            return ""
        return self.var.get()

    def set(self, value: str) -> None:
        """Programmatically set the input value."""
        self._hide_placeholder()
        self.var.set(value)
        if not value and self._placeholder:
            self._show_placeholder()

    def clear(self) -> None:
        """Reset the input back to empty (or placeholder if unfocused)."""
        self._showing_placeholder = False
        self.var.set("")
        if self._is_pin:
            self._hidden = True
            self.entry.config(show="•")
            self._toggle_btn.config(text="Show")
        focused = self.focus_get() is self.entry
        if self._placeholder and not focused:
            self._show_placeholder()
        else:
            self.entry.config(fg=COLORS["text"])

    def focus(self) -> None:
        self.entry.focus_set()

    def bind_return(self, callback) -> None:
        self.entry.bind("<Return>", lambda _e: callback())


class InlineBanner(tk.Frame):
    """Inline error or success message box shown cleanly inside cards."""

    def __init__(self, parent, fonts: dict, anchor=None):
        super().__init__(parent, bg=COLORS["surface"], highlightthickness=1)
        self._fonts = fonts
        self._anchor = anchor
        self.label = tk.Label(
            self,
            text="",
            font=fonts["small_bold"],
            anchor="w",
            justify="left",
            wraplength=360,
        )
        self.label.pack(fill="x", padx=12, pady=9)
        self._visible = False

    def set_anchor(self, widget) -> None:
        """Pack the banner immediately before this widget when shown."""
        self._anchor = widget

    def show(self, message: str, kind: str = "error", wraplength: int = 380) -> None:
        if kind == "success":
            bg = COLORS["success_bg"]
            border = COLORS["success_border"]
            fg = COLORS["success_text"]
        else:
            bg = COLORS["danger_bg"]
            border = COLORS["danger_border"]
            fg = COLORS["danger_text"]

        self.config(bg=bg, highlightbackground=border, highlightcolor=border)
        self.label.config(text=message, bg=bg, fg=fg, wraplength=wraplength)
        if not self._visible:
            pack_opts = {"fill": "x", "pady": (0, 14)}
            anchor = self._anchor
            if anchor is None:
                siblings = self.master.pack_slaves()
                if siblings:
                    anchor = siblings[0]
            if anchor is not None and anchor.winfo_manager() == "pack":
                pack_opts["before"] = anchor
            self.pack(**pack_opts)
            self._visible = True

    def clear(self) -> None:
        if self._visible:
            self.pack_forget()
            self._visible = False


def make_button(
    parent,
    text: str,
    command,
    fonts: dict,
    variant: str = "primary",
    padx: int = 16,
    pady: int = 10,
) -> tk.Button:
    """Create a clean flat button with subtle hover feedback."""
    if variant == "primary":
        bg = COLORS["primary"]
        hover = COLORS["primary_hover"]
        fg = "#FFFFFF"
        border_color = COLORS["primary"]
        btn_font = fonts["body_bold"]
    elif variant == "danger_ghost":
        bg = COLORS["surface"]
        hover = COLORS["danger_bg"]
        fg = COLORS["danger"]
        border_color = COLORS["border_strong"]
        btn_font = fonts["small_bold"]
    elif variant == "pill":
        bg = COLORS["primary_soft"]
        hover = COLORS["primary_border"]
        fg = COLORS["primary"]
        border_color = COLORS["primary_border"]
        btn_font = fonts["small_bold"]
    else:  # secondary
        bg = COLORS["secondary_bg"]
        hover = COLORS["secondary_hover"]
        fg = COLORS["text"]
        border_color = COLORS["border_strong"]
        btn_font = fonts["small_bold"]

    btn = tk.Button(
        parent,
        text=text,
        command=command,
        font=btn_font,
        bg=bg,
        fg=fg,
        activebackground=hover,
        activeforeground=fg,
        relief="flat",
        bd=0,
        highlightthickness=1,
        highlightbackground=border_color,
        highlightcolor=border_color,
        cursor="hand2",
        padx=padx,
        pady=pady,
    )

    btn.bind("<Enter>", lambda _e: btn.config(bg=hover))
    btn.bind("<Leave>", lambda _e: btn.config(bg=bg))
    return btn


def draw_brand_mark(parent, size: int = 34, bg: str = COLORS["surface"]) -> tk.Canvas:
    """Draw a minimal geometric bank emblem."""
    canvas = tk.Canvas(
        parent, width=size, height=size, bg=bg, highlightthickness=0, bd=0
    )
    pad = 2
    canvas.create_oval(
        pad, pad, size - pad, size - pad, fill=COLORS["primary"], outline=""
    )
    # Minimal ledger/bank bars
    bar_w = max(3, int(size * 0.11))
    top_y = int(size * 0.34)
    bot_y = int(size * 0.70)
    mid_x = size // 2
    gap = int(size * 0.19)
    # Roof line
    canvas.create_polygon(
        mid_x,
        int(size * 0.22),
        int(size * 0.25),
        top_y + 2,
        int(size * 0.75),
        top_y + 2,
        fill="#FFFFFF",
        outline="",
    )
    # Pillars
    for offset in (-gap, 0, gap):
        cx = mid_x + offset
        canvas.create_rectangle(
            cx - bar_w // 2,
            top_y + 4,
            cx + bar_w // 2 + 1,
            bot_y - 3,
            fill="#FFFFFF",
            outline="",
        )
    # Base line
    canvas.create_rectangle(
        int(size * 0.24),
        bot_y - 1,
        int(size * 0.76),
        bot_y + 2,
        fill="#FFFFFF",
        outline="",
    )
    return canvas


class BankingApp(tk.Tk):
    """Main desktop application window managing Auth and Dashboard screens."""

    def __init__(self):
        super().__init__()
        self.title("Ledger Bank")
        self.configure(bg=COLORS["bg"])

        # Center comfortably on screen with sensible resize bounds
        win_w, win_h = 900, 680
        self.minsize(700, 580)
        screen_w = self.winfo_screenwidth()
        screen_h = self.winfo_screenheight()
        pos_x = max(0, (screen_w - win_w) // 2)
        pos_y = max(0, (screen_h - win_h) // 2 - 16)
        self.geometry(f"{win_w}x{win_h}+{pos_x}+{pos_y}")

        self.fonts = self._build_fonts()
        self._configure_ttk_styles()

        self._ready = False
        try:
            self.bank = BankSystem()
        except ValueError as exc:
            messagebox.showerror("Data Error", str(exc))
            self.destroy()
            return
        self._ready = True

        self.current_account: BankAccount | None = None
        self.active_auth_tab = "login"
        self.active_dash_tab = "deposit"

        # Container swapping between Auth and Dashboard screens
        self.screen_container = tk.Frame(self, bg=COLORS["bg"])
        self.screen_container.pack(fill="both", expand=True)

        self._build_auth_screen()
        self._build_dashboard_screen()
        self._show_auth_screen()

    def _build_fonts(self) -> dict:
        available = set(tkfont.families())
        family = (
            "Segoe UI"
            if "Segoe UI" in available
            else ("Helvetica Neue" if "Helvetica Neue" in available else "Arial")
        )
        return {
            "brand": (family, 15, "bold"),
            "title": (family, 20, "bold"),
            "balance": (family, 32, "bold"),
            "heading": (family, 14, "bold"),
            "body": (family, 11),
            "body_bold": (family, 11, "bold"),
            "small": (family, 9),
            "small_bold": (family, 9, "bold"),
            "acct_big": (family, 22, "bold"),
        }

    def _configure_ttk_styles(self) -> None:
        style = ttk.Style(self)
        style.theme_use("clam")
        family = self.fonts["body"][0]

        style.configure(
            "Ledger.Treeview",
            background=COLORS["surface"],
            fieldbackground=COLORS["surface"],
            foreground=COLORS["text"],
            rowheight=36,
            borderwidth=0,
            relief="flat",
            font=(family, 10),
        )
        style.configure(
            "Ledger.Treeview.Heading",
            background=COLORS["surface_alt"],
            foreground=COLORS["text_muted"],
            relief="flat",
            borderwidth=0,
            padding=(10, 8),
            font=(family, 9, "bold"),
        )
        style.map(
            "Ledger.Treeview",
            background=[("selected", COLORS["primary_soft"])],
            foreground=[("selected", COLORS["text"])],
        )
        style.map(
            "Ledger.Treeview.Heading",
            background=[("active", COLORS["border"])],
        )
        style.configure(
            "Ledger.Vertical.TScrollbar",
            background=COLORS["border_strong"],
            troughcolor=COLORS["surface_alt"],
            borderwidth=0,
            arrowsize=0,
            width=10,
        )

    # ------------------------------------------------------------------
    # Screen Switching
    # ------------------------------------------------------------------

    def _show_auth_screen(self) -> None:
        self.dashboard_frame.pack_forget()
        self.auth_frame.pack(fill="both", expand=True)
        self._switch_auth_tab("login")
        self.login_acct_input.focus()

    def _show_dashboard_screen(self, account: BankAccount) -> None:
        self.current_account = account
        self.auth_frame.pack_forget()
        self.dashboard_frame.pack(fill="both", expand=True)
        self._refresh_dashboard()
        self._switch_dash_tab("deposit")

    # ------------------------------------------------------------------
    # Auth Screen (Login / Create Account)
    # ------------------------------------------------------------------

    def _build_auth_screen(self) -> None:
        self.auth_frame = tk.Frame(self.screen_container, bg=COLORS["bg"])
        self.auth_frame.grid_rowconfigure(0, weight=1)
        self.auth_frame.grid_rowconfigure(2, weight=1)
        self.auth_frame.grid_columnconfigure(0, weight=1)

        # Centered card
        card = tk.Frame(
            self.auth_frame,
            bg=COLORS["surface"],
            highlightthickness=1,
            highlightbackground=COLORS["border"],
        )
        card.grid(row=1, column=0, padx=24, pady=24, sticky="n")

        body = tk.Frame(card, bg=COLORS["surface"])
        body.pack(fill="x", padx=32, pady=30)

        # Brand header
        brand_row = tk.Frame(body, bg=COLORS["surface"])
        brand_row.pack(fill="x", pady=(0, 6))
        draw_brand_mark(brand_row, size=36, bg=COLORS["surface"]).pack(side="left")

        brand_text = tk.Frame(brand_row, bg=COLORS["surface"])
        brand_text.pack(side="left", padx=(10, 0))
        tk.Label(
            brand_text,
            text="Ledger Bank",
            font=self.fonts["brand"],
            bg=COLORS["surface"],
            fg=COLORS["text"],
        ).pack(anchor="w")
        tk.Label(
            brand_text,
            text="Personal Banking Desktop",
            font=self.fonts["small"],
            bg=COLORS["surface"],
            fg=COLORS["text_muted"],
        ).pack(anchor="w")

        # Segmented Auth Tab Switcher
        tab_bar = tk.Frame(
            body,
            bg=COLORS["bg"],
            highlightthickness=1,
            highlightbackground=COLORS["border"],
        )
        tab_bar.pack(fill="x", pady=(20, 20))
        tab_bar.grid_columnconfigure(0, weight=1)
        tab_bar.grid_columnconfigure(1, weight=1)

        self.login_tab_btn = tk.Button(
            tab_bar,
            text="Login",
            font=self.fonts["small_bold"],
            relief="flat",
            bd=0,
            cursor="hand2",
            pady=9,
            command=lambda: self._switch_auth_tab("login"),
        )
        self.login_tab_btn.grid(row=0, column=0, sticky="ew", padx=3, pady=3)

        self.create_tab_btn = tk.Button(
            tab_bar,
            text="Create Account",
            font=self.fonts["small_bold"],
            relief="flat",
            bd=0,
            cursor="hand2",
            pady=9,
            command=lambda: self._switch_auth_tab("create"),
        )
        self.create_tab_btn.grid(row=0, column=1, sticky="ew", padx=3, pady=3)

        # Inline Auth Feedback Banner
        self.auth_banner = InlineBanner(body, self.fonts)

        # Container for Login / Create forms
        self.auth_forms_container = tk.Frame(body, bg=COLORS["surface"])
        self.auth_forms_container.pack(fill="x")
        self.auth_banner.set_anchor(self.auth_forms_container)

        # --- Login Form ---
        self.login_form = tk.Frame(self.auth_forms_container, bg=COLORS["surface"])
        tk.Label(
            self.login_form,
            text="Account Number",
            font=self.fonts["small_bold"],
            bg=COLORS["surface"],
            fg=COLORS["text"],
        ).pack(anchor="w", pady=(0, 5))
        self.login_acct_input = StyledInput(
            self.login_form, self.fonts, placeholder="e.g. 1001"
        )
        self.login_acct_input.pack(fill="x", pady=(0, 14))

        tk.Label(
            self.login_form,
            text="4-Digit PIN",
            font=self.fonts["small_bold"],
            bg=COLORS["surface"],
            fg=COLORS["text"],
        ).pack(anchor="w", pady=(0, 5))
        self.login_pin_input = StyledInput(
            self.login_form, self.fonts, is_pin=True, placeholder="••••"
        )
        self.login_pin_input.pack(fill="x", pady=(0, 20))

        self.login_acct_input.bind_return(self._handle_login)
        self.login_pin_input.bind_return(self._handle_login)

        make_button(
            self.login_form,
            text="Sign In",
            command=self._handle_login,
            fonts=self.fonts,
            variant="primary",
            pady=11,
        ).pack(fill="x")

        tk.Label(
            self.login_form,
            text="New here? Switch to Create Account to get an account number.",
            font=self.fonts["small"],
            bg=COLORS["surface"],
            fg=COLORS["text_muted"],
            wraplength=340,
            justify="center",
        ).pack(pady=(14, 0))

        # --- Create Account Form ---
        self.create_form = tk.Frame(self.auth_forms_container, bg=COLORS["surface"])
        tk.Label(
            self.create_form,
            text="Full Name",
            font=self.fonts["small_bold"],
            bg=COLORS["surface"],
            fg=COLORS["text"],
        ).pack(anchor="w", pady=(0, 5))
        self.create_name_input = StyledInput(
            self.create_form, self.fonts, placeholder="e.g. Jordan Rivera"
        )
        self.create_name_input.pack(fill="x", pady=(0, 14))

        tk.Label(
            self.create_form,
            text="Choose a 4-Digit PIN",
            font=self.fonts["small_bold"],
            bg=COLORS["surface"],
            fg=COLORS["text"],
        ).pack(anchor="w", pady=(0, 5))
        self.create_pin_input = StyledInput(
            self.create_form, self.fonts, is_pin=True, placeholder="4 numeric digits"
        )
        self.create_pin_input.pack(fill="x", pady=(0, 6))

        tk.Label(
            self.create_form,
            text="Your sequential account number will be assigned automatically.",
            font=self.fonts["small"],
            bg=COLORS["surface"],
            fg=COLORS["text_muted"],
        ).pack(anchor="w", pady=(0, 16))

        self.create_name_input.bind_return(self._handle_create_account)
        self.create_pin_input.bind_return(self._handle_create_account)

        make_button(
            self.create_form,
            text="Create Account",
            command=self._handle_create_account,
            fonts=self.fonts,
            variant="primary",
            pady=11,
        ).pack(fill="x")

        # Highlighted new-account number card (hidden until account is created)
        self.created_acct_card = tk.Frame(
            self.create_form,
            bg=COLORS["success_bg"],
            highlightthickness=1,
            highlightbackground=COLORS["success_border"],
        )
        tk.Label(
            self.created_acct_card,
            text="YOUR NEW ACCOUNT NUMBER",
            font=self.fonts["small_bold"],
            bg=COLORS["success_bg"],
            fg=COLORS["success_text"],
        ).pack(pady=(12, 2))
        self.created_acct_num_label = tk.Label(
            self.created_acct_card,
            text="1001",
            font=self.fonts["acct_big"],
            bg=COLORS["success_bg"],
            fg=COLORS["success_text"],
        )
        self.created_acct_num_label.pack(pady=(0, 8))
        make_button(
            self.created_acct_card,
            text="Go to Login",
            command=self._proceed_to_login_after_create,
            fonts=self.fonts,
            variant="secondary",
            padx=14,
            pady=6,
        ).pack(pady=(0, 12))

        # Ensure consistent card width without clipping content
        spacer = tk.Frame(body, bg=COLORS["surface"], width=366, height=1)
        spacer.pack(fill="x")

    def _switch_auth_tab(self, tab: str) -> None:
        self.active_auth_tab = tab
        self.auth_banner.clear()

        if tab == "login":
            self.login_tab_btn.config(
                bg=COLORS["surface"], fg=COLORS["text"]
            )
            self.create_tab_btn.config(
                bg=COLORS["bg"], fg=COLORS["text_muted"]
            )
            self.create_form.pack_forget()
            self.login_form.pack(fill="x")
            if self.login_acct_input.get():
                self.login_pin_input.focus()
            else:
                self.login_acct_input.focus()
        else:
            self.create_tab_btn.config(
                bg=COLORS["surface"], fg=COLORS["text"]
            )
            self.login_tab_btn.config(
                bg=COLORS["bg"], fg=COLORS["text_muted"]
            )
            self.login_form.pack_forget()
            self.created_acct_card.pack_forget()
            self.create_form.pack(fill="x")
            self.create_name_input.focus()

    def _handle_login(self) -> None:
        acct_num = self.login_acct_input.get()
        pin = self.login_pin_input.get()
        try:
            account = self.bank.login(acct_num, pin)
        except ValueError as exc:
            self.auth_banner.show(str(exc), kind="error", wraplength=340)
            return

        self.auth_banner.clear()
        self.login_pin_input.clear()
        self._show_dashboard_screen(account)

    def _handle_create_account(self) -> None:
        full_name = self.create_name_input.get()
        pin = self.create_pin_input.get()
        try:
            account = self.bank.create_account(full_name, pin)
        except ValueError as exc:
            self.created_acct_card.pack_forget()
            self.auth_banner.show(str(exc), kind="error", wraplength=340)
            return

        self.create_name_input.clear()
        self.create_pin_input.clear()
        self.login_acct_input.set(account.account_number)
        self.login_pin_input.clear()

        self.auth_banner.show(
            f"Account created for {account.full_name}. Save your account number below.",
            kind="success",
            wraplength=340,
        )
        self.created_acct_num_label.config(text=f"#{account.account_number}")
        self.created_acct_card.pack(fill="x", pady=(14, 0))

    def _proceed_to_login_after_create(self) -> None:
        self._switch_auth_tab("login")
        self.login_pin_input.focus()

    # ------------------------------------------------------------------
    # Dashboard Screen
    # ------------------------------------------------------------------

    def _build_dashboard_screen(self) -> None:
        self.dashboard_frame = tk.Frame(self.screen_container, bg=COLORS["bg"])

        # Top Header Bar
        header = tk.Frame(
            self.dashboard_frame,
            bg=COLORS["surface"],
            highlightthickness=1,
            highlightbackground=COLORS["border"],
        )
        header.pack(fill="x")

        header_inner = tk.Frame(header, bg=COLORS["surface"])
        header_inner.pack(fill="x", padx=28, pady=14)

        left_header = tk.Frame(header_inner, bg=COLORS["surface"])
        left_header.pack(side="left")
        draw_brand_mark(left_header, size=34, bg=COLORS["surface"]).pack(side="left")

        user_meta = tk.Frame(left_header, bg=COLORS["surface"])
        user_meta.pack(side="left", padx=(12, 0))

        self.header_name_label = tk.Label(
            user_meta,
            text="Welcome",
            font=self.fonts["body_bold"],
            bg=COLORS["surface"],
            fg=COLORS["text"],
        )
        self.header_name_label.pack(anchor="w")

        self.header_acct_label = tk.Label(
            user_meta,
            text="Account #1001",
            font=self.fonts["small"],
            bg=COLORS["surface"],
            fg=COLORS["text_muted"],
        )
        self.header_acct_label.pack(anchor="w")

        make_button(
            header_inner,
            text="Logout",
            command=self._handle_logout,
            fonts=self.fonts,
            variant="danger_ghost",
            padx=16,
            pady=7,
        ).pack(side="right")

        # Main Responsive Content Area
        content = tk.Frame(self.dashboard_frame, bg=COLORS["bg"])
        content.pack(fill="both", expand=True, padx=28, pady=22)

        # Balance Card
        balance_card = tk.Frame(
            content,
            bg=COLORS["surface"],
            highlightthickness=1,
            highlightbackground=COLORS["border"],
        )
        balance_card.pack(fill="x", pady=(0, 18))

        bal_inner = tk.Frame(balance_card, bg=COLORS["surface"])
        bal_inner.pack(fill="x", padx=26, pady=22)

        bal_left = tk.Frame(bal_inner, bg=COLORS["surface"])
        bal_left.pack(side="left", fill="x", expand=True)

        tk.Label(
            bal_left,
            text="CURRENT BALANCE",
            font=self.fonts["small_bold"],
            bg=COLORS["surface"],
            fg=COLORS["text_muted"],
        ).pack(anchor="w")

        self.balance_value_label = tk.Label(
            bal_left,
            text="$0.00",
            font=self.fonts["balance"],
            bg=COLORS["surface"],
            fg=COLORS["text"],
        )
        self.balance_value_label.pack(anchor="w", pady=(4, 0))

        # Subtle summary stats on the right
        stats_right = tk.Frame(bal_inner, bg=COLORS["surface"])
        stats_right.pack(side="right", anchor="center")

        in_box = tk.Frame(stats_right, bg=COLORS["surface"])
        in_box.pack(side="left", padx=(0, 22))
        tk.Label(
            in_box,
            text="TOTAL IN",
            font=self.fonts["small_bold"],
            bg=COLORS["surface"],
            fg=COLORS["text_subtle"],
        ).pack(anchor="e")
        self.total_in_label = tk.Label(
            in_box,
            text="+$0.00",
            font=self.fonts["heading"],
            bg=COLORS["surface"],
            fg=COLORS["success"],
        )
        self.total_in_label.pack(anchor="e", pady=(2, 0))

        out_box = tk.Frame(stats_right, bg=COLORS["surface"])
        out_box.pack(side="left")
        tk.Label(
            out_box,
            text="TOTAL OUT",
            font=self.fonts["small_bold"],
            bg=COLORS["surface"],
            fg=COLORS["text_subtle"],
        ).pack(anchor="e")
        self.total_out_label = tk.Label(
            out_box,
            text="-$0.00",
            font=self.fonts["heading"],
            bg=COLORS["surface"],
            fg=COLORS["danger"],
        )
        self.total_out_label.pack(anchor="e", pady=(2, 0))

        # Action Navigation Bar
        nav_frame = tk.Frame(content, bg=COLORS["bg"])
        nav_frame.pack(fill="x", pady=(0, 14))

        self.dash_nav_buttons: dict[str, tk.Button] = {}
        nav_items = [
            ("deposit", "Deposit"),
            ("withdraw", "Withdraw"),
            ("transfer", "Transfer"),
            ("history", "Transaction History"),
        ]
        for key, label in nav_items:
            btn = tk.Button(
                nav_frame,
                text=label,
                font=self.fonts["small_bold"],
                relief="flat",
                bd=0,
                cursor="hand2",
                padx=18,
                pady=9,
                highlightthickness=1,
                command=lambda k=key: self._switch_dash_tab(k),
            )
            btn.pack(side="left", padx=(0, 8))
            self.dash_nav_buttons[key] = btn

        # Active Action Card
        self.action_card = tk.Frame(
            content,
            bg=COLORS["surface"],
            highlightthickness=1,
            highlightbackground=COLORS["border"],
        )
        self.action_card.pack(fill="both", expand=True)

        self.action_views: dict[str, tk.Frame] = {
            "deposit": self._build_deposit_view(self.action_card),
            "withdraw": self._build_withdraw_view(self.action_card),
            "transfer": self._build_transfer_view(self.action_card),
            "history": self._build_history_view(self.action_card),
        }

    def _build_deposit_view(self, parent) -> tk.Frame:
        view = tk.Frame(parent, bg=COLORS["surface"])
        inner = tk.Frame(view, bg=COLORS["surface"])
        inner.pack(anchor="nw", fill="x", padx=26, pady=24)

        tk.Label(
            inner,
            text="Deposit Funds",
            font=self.fonts["heading"],
            bg=COLORS["surface"],
            fg=COLORS["text"],
        ).pack(anchor="w")
        tk.Label(
            inner,
            text="Add money to your account instantly.",
            font=self.fonts["small"],
            bg=COLORS["surface"],
            fg=COLORS["text_muted"],
        ).pack(anchor="w", pady=(2, 16))

        form = tk.Frame(inner, bg=COLORS["surface"])
        form.pack(anchor="w", fill="x")

        self.deposit_banner = InlineBanner(form, self.fonts)

        tk.Label(
            form,
            text="Amount",
            font=self.fonts["small_bold"],
            bg=COLORS["surface"],
            fg=COLORS["text"],
        ).pack(anchor="w", pady=(0, 5))

        input_row = tk.Frame(form, bg=COLORS["surface"])
        input_row.pack(fill="x", pady=(0, 12))
        self.deposit_amount_input = StyledInput(
            input_row, self.fonts, prefix="$", placeholder="0.00"
        )
        self.deposit_amount_input.pack(side="left", fill="x", expand=True)
        self.deposit_amount_input.bind_return(self._handle_deposit)

        # Quick amount pills
        pills = tk.Frame(form, bg=COLORS["surface"])
        pills.pack(anchor="w", pady=(0, 18))
        for preset in (50, 100, 250, 500):
            make_button(
                pills,
                text=f"+${preset}",
                command=lambda p=preset: self.deposit_amount_input.set(f"{p:.2f}"),
                fonts=self.fonts,
                variant="pill",
                padx=12,
                pady=5,
            ).pack(side="left", padx=(0, 8))

        make_button(
            form,
            text="Confirm Deposit",
            command=self._handle_deposit,
            fonts=self.fonts,
            variant="primary",
            padx=22,
            pady=10,
        ).pack(anchor="w")

        return view

    def _build_withdraw_view(self, parent) -> tk.Frame:
        view = tk.Frame(parent, bg=COLORS["surface"])
        inner = tk.Frame(view, bg=COLORS["surface"])
        inner.pack(anchor="nw", fill="x", padx=26, pady=24)

        tk.Label(
            inner,
            text="Withdraw Funds",
            font=self.fonts["heading"],
            bg=COLORS["surface"],
            fg=COLORS["text"],
        ).pack(anchor="w")
        self.withdraw_hint_label = tk.Label(
            inner,
            text="Available balance: $0.00",
            font=self.fonts["small"],
            bg=COLORS["surface"],
            fg=COLORS["text_muted"],
        )
        self.withdraw_hint_label.pack(anchor="w", pady=(2, 16))

        form = tk.Frame(inner, bg=COLORS["surface"])
        form.pack(anchor="w", fill="x")

        self.withdraw_banner = InlineBanner(form, self.fonts)

        tk.Label(
            form,
            text="Amount",
            font=self.fonts["small_bold"],
            bg=COLORS["surface"],
            fg=COLORS["text"],
        ).pack(anchor="w", pady=(0, 5))

        self.withdraw_amount_input = StyledInput(
            form, self.fonts, prefix="$", placeholder="0.00"
        )
        self.withdraw_amount_input.pack(fill="x", pady=(0, 18))
        self.withdraw_amount_input.bind_return(self._handle_withdraw)

        make_button(
            form,
            text="Confirm Withdrawal",
            command=self._handle_withdraw,
            fonts=self.fonts,
            variant="primary",
            padx=22,
            pady=10,
        ).pack(anchor="w")

        return view

    def _build_transfer_view(self, parent) -> tk.Frame:
        view = tk.Frame(parent, bg=COLORS["surface"])
        inner = tk.Frame(view, bg=COLORS["surface"])
        inner.pack(anchor="nw", fill="x", padx=26, pady=24)

        tk.Label(
            inner,
            text="Transfer Funds",
            font=self.fonts["heading"],
            bg=COLORS["surface"],
            fg=COLORS["text"],
        ).pack(anchor="w")
        self.transfer_hint_label = tk.Label(
            inner,
            text="Send money to another account. Available: $0.00",
            font=self.fonts["small"],
            bg=COLORS["surface"],
            fg=COLORS["text_muted"],
        )
        self.transfer_hint_label.pack(anchor="w", pady=(2, 16))

        form = tk.Frame(inner, bg=COLORS["surface"])
        form.pack(anchor="w", fill="x")

        self.transfer_banner = InlineBanner(form, self.fonts)

        tk.Label(
            form,
            text="Recipient Account Number",
            font=self.fonts["small_bold"],
            bg=COLORS["surface"],
            fg=COLORS["text"],
        ).pack(anchor="w", pady=(0, 5))
        self.transfer_acct_input = StyledInput(
            form, self.fonts, placeholder="e.g. 1002"
        )
        self.transfer_acct_input.pack(fill="x", pady=(0, 14))

        tk.Label(
            form,
            text="Amount",
            font=self.fonts["small_bold"],
            bg=COLORS["surface"],
            fg=COLORS["text"],
        ).pack(anchor="w", pady=(0, 5))
        self.transfer_amount_input = StyledInput(
            form, self.fonts, prefix="$", placeholder="0.00"
        )
        self.transfer_amount_input.pack(fill="x", pady=(0, 18))

        self.transfer_acct_input.bind_return(self._handle_transfer)
        self.transfer_amount_input.bind_return(self._handle_transfer)

        make_button(
            form,
            text="Confirm Transfer",
            command=self._handle_transfer,
            fonts=self.fonts,
            variant="primary",
            padx=22,
            pady=10,
        ).pack(anchor="w")

        return view

    def _build_history_view(self, parent) -> tk.Frame:
        view = tk.Frame(parent, bg=COLORS["surface"])
        inner = tk.Frame(view, bg=COLORS["surface"])
        inner.pack(fill="both", expand=True, padx=26, pady=20)

        top = tk.Frame(inner, bg=COLORS["surface"])
        top.pack(fill="x", pady=(0, 12))

        tk.Label(
            top,
            text="Transaction History",
            font=self.fonts["heading"],
            bg=COLORS["surface"],
            fg=COLORS["text"],
        ).pack(side="left")

        self.history_count_label = tk.Label(
            top,
            text="0 transactions",
            font=self.fonts["small_bold"],
            bg=COLORS["surface"],
            fg=COLORS["text_muted"],
        )
        self.history_count_label.pack(side="right")

        # Table container
        self.table_container = tk.Frame(
            inner,
            bg=COLORS["surface"],
            highlightthickness=1,
            highlightbackground=COLORS["border"],
        )
        self.table_container.pack(fill="both", expand=True)

        columns = ("timestamp", "type", "details", "amount", "balance")
        self.history_tree = ttk.Treeview(
            self.table_container,
            columns=columns,
            show="headings",
            style="Ledger.Treeview",
            selectmode="browse",
        )
        self.history_tree.heading("timestamp", text="Timestamp", anchor="w")
        self.history_tree.heading("type", text="Type", anchor="w")
        self.history_tree.heading("details", text="Details", anchor="w")
        self.history_tree.heading("amount", text="Amount", anchor="e")
        self.history_tree.heading("balance", text="Balance", anchor="e")

        self.history_tree.column("timestamp", width=155, minwidth=130, anchor="w")
        self.history_tree.column("type", width=110, minwidth=90, anchor="w")
        self.history_tree.column("details", width=210, minwidth=120, anchor="w")
        self.history_tree.column("amount", width=110, minwidth=85, anchor="e")
        self.history_tree.column("balance", width=110, minwidth=85, anchor="e")

        self.history_tree.tag_configure(
            "credit", foreground=COLORS["success"], background=COLORS["surface"]
        )
        self.history_tree.tag_configure(
            "credit_alt",
            foreground=COLORS["success"],
            background=COLORS["surface_alt"],
        )
        self.history_tree.tag_configure(
            "debit", foreground=COLORS["danger"], background=COLORS["surface"]
        )
        self.history_tree.tag_configure(
            "debit_alt",
            foreground=COLORS["danger"],
            background=COLORS["surface_alt"],
        )

        scrollbar = ttk.Scrollbar(
            self.table_container,
            orient="vertical",
            command=self.history_tree.yview,
            style="Ledger.Vertical.TScrollbar",
        )
        self.history_tree.configure(yscrollcommand=scrollbar.set)

        self.history_tree.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        # Clean empty state overlay label
        self.empty_history_label = tk.Label(
            self.table_container,
            text="No transactions yet. Make a deposit to get started.",
            font=self.fonts["body"],
            bg=COLORS["surface"],
            fg=COLORS["text_muted"],
        )

        return view

    # ------------------------------------------------------------------
    # Dashboard Actions & Refresh
    # ------------------------------------------------------------------

    def _switch_dash_tab(self, tab: str) -> None:
        self.active_dash_tab = tab
        for key, btn in self.dash_nav_buttons.items():
            if key == tab:
                btn.config(
                    bg=COLORS["nav_active_bg"],
                    fg=COLORS["nav_active_fg"],
                    highlightbackground=COLORS["nav_active_bg"],
                    highlightcolor=COLORS["nav_active_bg"],
                )
            else:
                btn.config(
                    bg=COLORS["surface"],
                    fg=COLORS["text_muted"],
                    highlightbackground=COLORS["border"],
                    highlightcolor=COLORS["border"],
                )

        for key, view in self.action_views.items():
            if key == tab:
                view.pack(fill="both", expand=True)
            else:
                view.pack_forget()

        # Clear stale inline banners when switching views
        self.deposit_banner.clear()
        self.withdraw_banner.clear()
        self.transfer_banner.clear()

        if tab == "deposit":
            self.deposit_amount_input.focus()
        elif tab == "withdraw":
            self.withdraw_amount_input.focus()
        elif tab == "transfer":
            self.transfer_acct_input.focus()
        elif tab == "history":
            self._populate_history()

    def _refresh_dashboard(self) -> None:
        if not self.current_account:
            return
        acct = self.current_account
        self.header_name_label.config(text=acct.full_name)
        self.header_acct_label.config(text=f"Account #{acct.account_number}")
        self.balance_value_label.config(text=f"${acct.balance:,.2f}")

        total_in, total_out = acct.get_totals()
        self.total_in_label.config(text=f"+${total_in:,.2f}")
        self.total_out_label.config(text=f"-${total_out:,.2f}")

        self.withdraw_hint_label.config(
            text=f"Available balance: ${acct.balance:,.2f}"
        )
        self.transfer_hint_label.config(
            text=f"Send money to another account. Available: ${acct.balance:,.2f}"
        )
        self._populate_history()

    def _populate_history(self) -> None:
        for row_id in self.history_tree.get_children():
            self.history_tree.delete(row_id)

        if not self.current_account:
            return

        transactions = self.current_account.get_transactions(newest_first=True)
        count = len(transactions)
        self.history_count_label.config(
            text=f"{count} transaction" if count == 1 else f"{count} transactions"
        )

        if not transactions:
            self.empty_history_label.place(relx=0.5, rely=0.55, anchor="center")
            return

        self.empty_history_label.place_forget()
        for idx, tx in enumerate(transactions):
            tx_type = tx.get("type", "")
            amount = float(tx.get("amount", 0.0))
            balance_after = float(tx.get("balance_after", 0.0))
            is_credit = tx_type in ("Deposit", "Transfer In")
            signed_amount = f"+${amount:,.2f}" if is_credit else f"-${amount:,.2f}"
            tag = ("credit_alt" if idx % 2 else "credit") if is_credit else (
                "debit_alt" if idx % 2 else "debit"
            )
            self.history_tree.insert(
                "",
                "end",
                values=(
                    tx.get("timestamp", ""),
                    tx_type,
                    tx.get("note", ""),
                    signed_amount,
                    f"${balance_after:,.2f}",
                ),
                tags=(tag,),
            )

    def _handle_deposit(self) -> None:
        if not self.current_account:
            return
        raw_amount = self.deposit_amount_input.get()
        try:
            acct = self.bank.deposit(self.current_account.account_number, raw_amount)
        except ValueError as exc:
            self.deposit_banner.show(str(exc), kind="error", wraplength=520)
            return

        latest = acct.transactions[-1]["amount"]
        self.deposit_amount_input.clear()
        self._refresh_dashboard()
        self.deposit_banner.show(
            f"Deposited ${latest:,.2f}. New balance: ${acct.balance:,.2f}.",
            kind="success",
            wraplength=520,
        )

    def _handle_withdraw(self) -> None:
        if not self.current_account:
            return
        raw_amount = self.withdraw_amount_input.get()
        try:
            acct = self.bank.withdraw(self.current_account.account_number, raw_amount)
        except ValueError as exc:
            self.withdraw_banner.show(str(exc), kind="error", wraplength=520)
            return

        latest = acct.transactions[-1]["amount"]
        self.withdraw_amount_input.clear()
        self._refresh_dashboard()
        self.withdraw_banner.show(
            f"Withdrew ${latest:,.2f}. New balance: ${acct.balance:,.2f}.",
            kind="success",
            wraplength=520,
        )

    def _handle_transfer(self) -> None:
        if not self.current_account:
            return
        recipient_num = self.transfer_acct_input.get()
        raw_amount = self.transfer_amount_input.get()
        try:
            sender, recipient = self.bank.transfer(
                self.current_account.account_number, recipient_num, raw_amount
            )
        except ValueError as exc:
            self.transfer_banner.show(str(exc), kind="error", wraplength=520)
            return

        latest = sender.transactions[-1]["amount"]
        self.transfer_acct_input.clear()
        self.transfer_amount_input.clear()
        self._refresh_dashboard()
        self.transfer_banner.show(
            f"Transferred ${latest:,.2f} to {recipient.full_name} "
            f"(#{recipient.account_number}). New balance: ${sender.balance:,.2f}.",
            kind="success",
            wraplength=520,
        )

    def _handle_logout(self) -> None:
        self.current_account = None
        self.deposit_amount_input.clear()
        self.withdraw_amount_input.clear()
        self.transfer_acct_input.clear()
        self.transfer_amount_input.clear()
        self.login_pin_input.clear()
        self._show_auth_screen()


def run_app() -> None:
    """Launch the Ledger Bank desktop application."""
    app = BankingApp()
    if getattr(app, "_ready", False):
        app.mainloop()
