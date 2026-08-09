"""
Overwatch Ban Helper - Main Application
"""
import path_setup  # noqa: F401

import tkinter as tk
from tkinter import ttk, scrolledtext, messagebox
import threading
from datetime import datetime
import os
import ctypes
import hashlib
import time
from PIL import Image, ImageTk

from screen_capture import ScreenCapture
from image_analyzer import ImageAnalyzer
from winrate_fetcher import WinrateFetcher
from ban_suggester import BanSuggester
from config_manager import ConfigManager, PLATFORMS, REGIONS, TIERS, ROLE_QUEUES
import hero_data


def configure_windows_dpi_awareness():
    """Use Windows DPI scaling settings for this process."""
    if os.name != "nt":
        return

    try:
        # SYSTEM_DPI_AWARE: obey Windows scale settings (e.g., 125%, 150%)
        ctypes.windll.shcore.SetProcessDpiAwareness(1)
        return
    except Exception:
        pass

    try:
        # Fallback for older Windows versions
        ctypes.windll.user32.SetProcessDPIAware()
    except Exception:
        pass


def apply_windows_tk_scaling(root):
    """Apply Tk scaling based on current window DPI."""
    if os.name != "nt":
        return

    try:
        dpi = ctypes.windll.user32.GetDpiForWindow(root.winfo_id())
        if dpi:
            root.tk.call('tk', 'scaling', dpi / 72.0)
            return
    except Exception:
        pass

    try:
        dpi = float(root.winfo_fpixels('1i'))
        root.tk.call('tk', 'scaling', dpi / 72.0)
    except Exception:
        pass


class OverwatchBanHelperApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Overwatch Ban Helper")
        self.root.geometry("1400x900")
        
        # Configure colors
        self.colors = {
            'bg_primary': '#0a0e27',
            'bg_secondary': '#1a1f3a',
            'accent': '#ff4655',
            'accent_light': '#ffa6b0',
            'text_light': '#ffffff',
            'text_dim': '#c0c0c0',
            'success': '#00ff88',
            'warning': '#ffaa00',
            'panel_bg': '#151a33'
        }
        
        # Initialize components
        self.config = ConfigManager()
        self.screen_capture = ScreenCapture()
        self.image_analyzer = None  # Lazy load OCR
        self.winrate_fetcher = WinrateFetcher(
            platform=self.config.get_platform(),
            region=self.config.get_region(),
            tier=self.config.get_tier(),
            role_queue=self.config.get_role_queue(),
            competitive_number=self.config.get_competitive_number(),
        )
        self.ban_suggester = BanSuggester()
        
        # State
        self.is_analyzing = False
        self.last_map = None
        self.last_suggestions = []
        self.auto_capture_job = None
        self.auto_debounce_job = None
        self.auto_pending_screenshot = None
        self.auto_pending_signature = None
        self.auto_last_signature = None
        self.auto_last_analysis_ts = 0.0
        self.auto_heartbeat_seconds = 3
        self.auto_debounce_ms = 800
        self.last_map_region_signature = None
        
        # Create UI
        self.create_ui()
        
        # Set window icon and style
        self.style_ui()

        # Initialize auto-capture state
        self.auto_capture_var.set(self.config.get_auto_capture_enabled())
        self.auto_interval_var.set(str(self.config.get_auto_capture_interval()))
        if self.auto_capture_var.get():
            self._schedule_next_auto_capture(delay_ms=250)
    
    def create_ui(self):
        """Create the user interface"""
        # Configure root window background
        self.root.configure(bg=self.colors['bg_primary'])
        
        # Title
        title_frame = tk.Frame(self.root, bg=self.colors['bg_secondary'], pady=20)
        title_frame.pack(fill=tk.X)
        
        title_label = tk.Label(
            title_frame, 
            text="🎮 Overwatch Ban Helper",
            font=("Segoe UI", 24, "bold"),
            bg=self.colors['bg_secondary'],
            fg=self.colors['accent']
        )
        title_label.pack()
        
        subtitle_label = tk.Label(
            title_frame,
            text="Smart ban suggestions based on hero statistics",
            font=("Segoe UI", 12),
            bg=self.colors['bg_secondary'],
            fg=self.colors['text_dim']
        )
        subtitle_label.pack(pady=(5, 0))
        
        # Settings Frame
        self.create_settings_frame()
        
        # Action Frame
        self.create_action_frame()
        
        # Results Frame
        self.create_results_frame()
        
        # Log Frame
        self.create_log_frame()
        
        # Status Bar
        self.create_status_bar()
    
    def create_settings_frame(self):
        """Create compact single-line settings panel"""
        settings_frame = tk.Frame(
            self.root, 
            bg=self.colors['bg_secondary'],
            height=50
        )
        settings_frame.pack(fill=tk.X, padx=15, pady=5)
        settings_frame.pack_propagate(False)  # Fix height at 50px
        
        # Create horizontal container
        settings_content = tk.Frame(settings_frame, bg=self.colors['bg_secondary'])
        settings_content.pack(fill=tk.BOTH, expand=True, padx=8, pady=6)
        
        # Title
        tk.Label(
            settings_content,
            text="⚙️ Settings:",
            font=("Segoe UI", 11, "bold"),
            bg=self.colors['bg_secondary'],
            fg=self.colors['accent']
        ).pack(side=tk.LEFT, padx=(0, 10))
        
        # Platform
        tk.Label(
            settings_content,
            text="Platform:",
            font=("Segoe UI", 10),
            bg=self.colors['bg_secondary'],
            fg=self.colors['text_light']
        ).pack(side=tk.LEFT, padx=(0, 3))
        self.platform_var = tk.StringVar(value=self.config.get_platform())
        platform_combo = ttk.Combobox(
            settings_content,
            textvariable=self.platform_var,
            values=PLATFORMS,
            state="readonly",
            width=8,
            font=("Segoe UI", 10)
        )
        platform_combo.pack(side=tk.LEFT, padx=(0, 15))
        platform_combo.bind("<<ComboboxSelected>>", self.on_settings_changed)
        
        # Region
        tk.Label(
            settings_content,
            text="Region:",
            font=("Segoe UI", 10),
            bg=self.colors['bg_secondary'],
            fg=self.colors['text_light']
        ).pack(side=tk.LEFT, padx=(0, 3))
        self.region_var = tk.StringVar(value=self.config.get_region())
        region_combo = ttk.Combobox(
            settings_content,
            textvariable=self.region_var,
            values=REGIONS,
            state="readonly",
            width=10,
            font=("Segoe UI", 10)
        )
        region_combo.pack(side=tk.LEFT, padx=(0, 15))
        region_combo.bind("<<ComboboxSelected>>", self.on_settings_changed)
        
        # Tier/Rank
        tk.Label(
            settings_content,
            text="Rank:",
            font=("Segoe UI", 10),
            bg=self.colors['bg_secondary'],
            fg=self.colors['text_light']
        ).pack(side=tk.LEFT, padx=(0, 3))
        self.tier_var = tk.StringVar(value=self.config.get_tier())
        tier_combo = ttk.Combobox(
            settings_content,
            textvariable=self.tier_var,
            values=TIERS,
            state="readonly",
            width=10,
            font=("Segoe UI", 10)
        )
        tier_combo.pack(side=tk.LEFT, padx=(0, 15))
        tier_combo.bind("<<ComboboxSelected>>", self.on_settings_changed)
        
        # Role Queue
        tk.Label(
            settings_content,
            text="Queue:",
            font=("Segoe UI", 10),
            bg=self.colors['bg_secondary'],
            fg=self.colors['text_light']
        ).pack(side=tk.LEFT, padx=(0, 3))
        self.role_queue_var = tk.StringVar(value="Role Queue")
        for rq_name, rq_val in ROLE_QUEUES.items():
            if rq_val == self.config.get_role_queue():
                self.role_queue_var.set(rq_name)
        rq_combo = ttk.Combobox(
            settings_content,
            textvariable=self.role_queue_var,
            values=list(ROLE_QUEUES.keys()),
            state="readonly",
            width=12,
            font=("Segoe UI", 10)
        )
        rq_combo.pack(side=tk.LEFT, padx=0)
        rq_combo.bind("<<ComboboxSelected>>", self.on_settings_changed)

        # Competitive Number (manual entry)
        tk.Label(
            settings_content,
            text="Comp #:",
            font=("Segoe UI", 10),
            bg=self.colors['bg_secondary'],
            fg=self.colors['text_light']
        ).pack(side=tk.LEFT, padx=(12, 3))
        self.comp_number_var = tk.StringVar(value=self.config.get_competitive_number())
        self.comp_number_var.trace("w", self._on_comp_number_change)
        comp_number_entry = tk.Entry(
            settings_content,
            textvariable=self.comp_number_var,
            width=3,
            font=("Segoe UI", 10),
            justify=tk.CENTER
        )
        comp_number_entry.pack(side=tk.LEFT, padx=(0, 15))

        # Map selection
        tk.Label(
            settings_content,
            text="Map:",
            font=("Segoe UI", 10),
            bg=self.colors['bg_secondary'],
            fg=self.colors['text_light']
        ).pack(side=tk.LEFT, padx=(12, 3))
        map_values = ["Auto"] + sorted(hero_data.MAPS, key=str.lower)
        selected_map = self.config.get_map_selection()
        if selected_map not in map_values:
            selected_map = "Auto"
        self.map_selection_var = tk.StringVar(value=selected_map)
        map_combo = ttk.Combobox(
            settings_content,
            textvariable=self.map_selection_var,
            values=map_values,
            state="readonly",
            width=20,
            font=("Segoe UI", 10)
        )
        map_combo.pack(side=tk.LEFT, padx=0)
        # Keep reference so we can update values after a manual refresh
        self.map_combo = map_combo
        map_combo.bind("<<ComboboxSelected>>", self.on_settings_changed)
        map_combo.bind("<KeyRelease>", self._on_map_keypress)
        # Also bind a global Key router that will forward letter keys to
        # the map key handler when the map combobox dropdown (popdown) is open.
        # Use '<Key>' and check `event.keysym` as some themes/widgets swallow
        # `event.char` when focus moves to the internal popdown listbox.
        self.root.bind_all('<Key>', self._global_keypress)
        # Bind key events on the internal popdown list so typing works when dropdown is open
        def _bind_popdown():
            try:
                popdown = map_combo.tk.call('ttk::combobox::PopdownWindow', map_combo)
                listbox = map_combo.nametowidget(popdown + '.f.l')
                listbox.bind('<KeyRelease>', self._on_map_keypress)
            except Exception:
                # Not critical; ignore binding failures
                pass

        # Attempt binding shortly after widget creation
        self.root.after(100, _bind_popdown)

        # Monitor popdown visibility and bind key events when it appears.
        self._popdown_bound = False
        def _watch_popdown():
            try:
                popdown = map_combo.tk.call('ttk::combobox::PopdownWindow', map_combo)
                listbox_path = popdown + '.f.l'
                w = map_combo.nametowidget(listbox_path)
                if w.winfo_ismapped() and not self._popdown_bound:
                    try:
                        w.bind('<KeyPress>', self._on_map_keypress)
                        self._popdown_bound = True
                    except Exception:
                        pass
                if not w.winfo_ismapped():
                    self._popdown_bound = False
            except Exception:
                self._popdown_bound = False
            finally:
                self.root.after(150, _watch_popdown)

        self.root.after(200, _watch_popdown)
        # Refresh maps button (manual refresh to update cache)
        refresh_btn = tk.Button(
            settings_content,
            text="↻",
            width=3,
            command=self._refresh_maps,
            font=("Segoe UI", 10),
            bg=self.colors['bg_secondary'],
            fg=self.colors['text_light']
        )
        refresh_btn.pack(side=tk.LEFT, padx=(6, 8))
        # Quick-search entry to type-map names (works even when dropdown is open)
        self.map_search_var = tk.StringVar()
        map_search_entry = tk.Entry(
            settings_content,
            textvariable=self.map_search_var,
            width=12,
            font=("Segoe UI", 10)
        )
        map_search_entry.pack(side=tk.LEFT, padx=(0, 8))
        map_search_entry.bind('<KeyRelease>', self._on_map_search_key)
    
    def create_action_frame(self):
        """Create action buttons frame"""
        action_frame = tk.Frame(self.root, bg=self.colors['bg_primary'], pady=10)
        action_frame.pack(fill=tk.X, padx=15, pady=5)
        self.analyze_button = tk.Button(
            action_frame,
            text="📸 Analyze Now",
            command=self.analyze_screen,
            font=("Segoe UI", 12, "bold"),
            bg=self.colors['accent'],
            fg=self.colors['text_light'],
            activebackground=self.colors['accent_light'],
            activeforeground=self.colors['text_light'],
            relief=tk.RAISED,
            borderwidth=2,
            padx=20,
            pady=10,
            cursor="hand2"
        )
        self.analyze_button.pack(side=tk.LEFT, padx=5)

        self.auto_capture_var = tk.BooleanVar(value=False)
        auto_check = tk.Checkbutton(
            action_frame,
            text="Auto capture",
            variable=self.auto_capture_var,
            command=self.on_auto_capture_toggle,
            font=("Segoe UI", 10, "bold"),
            bg=self.colors['bg_primary'],
            fg=self.colors['text_light'],
            activebackground=self.colors['bg_primary'],
            activeforeground=self.colors['text_light'],
            selectcolor=self.colors['bg_secondary']
        )
        auto_check.pack(side=tk.LEFT, padx=(12, 5))

        tk.Label(
            action_frame,
            text="Interval (s):",
            font=("Segoe UI", 10),
            bg=self.colors['bg_primary'],
            fg=self.colors['text_light']
        ).pack(side=tk.LEFT, padx=(8, 4))

        self.auto_interval_var = tk.StringVar(value="10")
        self.auto_interval_var.trace_add("write", self._on_auto_interval_change)
        interval_spinbox = tk.Spinbox(
            action_frame,
            from_=3,
            to=300,
            textvariable=self.auto_interval_var,
            width=5,
            font=("Segoe UI", 10),
            justify=tk.CENTER
        )
        interval_spinbox.pack(side=tk.LEFT, padx=(0, 10))
        
        clear_button = tk.Button(
            action_frame,
            text="🗑️ Clear Results",
            command=self.clear_results,
            font=("Segoe UI", 11),
            bg=self.colors['bg_secondary'],
            fg=self.colors['text_dim'],
            activebackground=self.colors['panel_bg'],
            activeforeground=self.colors['text_light'],
            relief=tk.RAISED,
            borderwidth=2,
            padx=15,
            pady=8,
            cursor="hand2"
        )
        clear_button.pack(side=tk.LEFT, padx=5)

    def _on_map_keypress(self, event):
        """Select the first map starting with the typed letter."""
        typed = (event.char or "").strip()
        if not typed or not typed.isalpha():
            return

        letter = typed.lower()
        map_values = ["Auto"] + sorted(hero_data.MAPS, key=str.lower)
        for map_name in map_values:
            if map_name.lower().startswith(letter):
                self.map_selection_var.set(map_name)
                self.on_settings_changed()
                break

    def _on_map_search_key(self, event):
        """Filter/select maps based on the search entry text."""
        query = (self.map_search_var.get() or '').strip().lower()
        if not query:
            return

        map_values = ["Auto"] + sorted(hero_data.MAPS, key=str.lower)
        for map_name in map_values:
            if map_name.lower().startswith(query):
                self.map_selection_var.set(map_name)
                self.on_settings_changed()
                break

    def _is_map_popdown_open(self):
        """Return True when the Combobox popdown list is currently mapped/visible."""
        try:
            popdown = self.map_combo.tk.call('ttk::combobox::PopdownWindow', self.map_combo)
            # Internal listbox widget path
            listbox_path = popdown + '.f.l'
            w = self.map_combo.nametowidget(listbox_path)
            return bool(w.winfo_ismapped())
        except Exception:
            return False

    def _global_keypress(self, event):
        """Route global keypresses to map search when appropriate."""
        # Derive a single-character representation (prefer event.char,
        # but fall back to keysym since some widgets clear event.char).
        ch = (event.char or '')
        if not ch:
            ks = (event.keysym or '')
            # keysym for letters is e.g. 'a' or 'A' (or 'A' when Shift), or 'n'
            ch = ks if len(ks) == 1 else ''

        if not ch or not ch.isalpha():
            return

        # If the map combobox popdown is open or the combobox/popdown has focus, forward the event
        if not getattr(self, 'map_combo', None):
            return

        try:
            focus_widget = None
            try:
                focus_widget = self.root.focus_get()
            except Exception:
                focus_widget = None

            forward = False
            # If popdown is visible, always forward
            if self._is_map_popdown_open():
                forward = True
            else:
                # If focus is directly on combobox widget, forward
                if focus_widget is not None:
                    try:
                        if focus_widget == self.map_combo:
                            forward = True
                        else:
                            # Try to detect the internal popdown listbox widget
                            try:
                                popdown = self.map_combo.tk.call('ttk::combobox::PopdownWindow', self.map_combo)
                                listbox_path = popdown + '.f.l'
                                listbox = None
                                try:
                                    listbox = self.map_combo.nametowidget(listbox_path)
                                except Exception:
                                    listbox = None

                                if listbox is not None and focus_widget == listbox:
                                    forward = True
                                else:
                                    # Fallback: compare string names safely
                                    try:
                                        if str(focus_widget).startswith(str(self.map_combo)):
                                            forward = True
                                    except Exception:
                                        pass
                            except Exception:
                                pass
                    except Exception:
                        pass

            if forward:
                try:
                    class _Evt:
                        def __init__(self, ch):
                            self.char = ch
                    self._on_map_keypress(_Evt(ch))
                except Exception:
                    pass
        except Exception:
            # Swallow unexpected errors in this non-critical routing code
            pass

    def _refresh_maps(self):
        """Manual refresh of map cache and update combobox values."""
        try:
            hero_data.refresh_maps_cache()
            map_values = ["Auto"] + sorted(hero_data.MAPS, key=str.lower)
            # Update combobox values safely
            try:
                self.map_combo['values'] = map_values
            except Exception:
                pass

            selected = self.map_selection_var.get()
            if selected not in map_values:
                self.map_selection_var.set('Auto')

            messagebox.showinfo("Maps refreshed", "Map list updated.")
        except Exception as e:
            messagebox.showerror("Error", f"Failed to refresh maps: {e}")
    
    def create_results_frame(self):
        """Create results display frame"""
        results_frame = tk.LabelFrame(
            self.root, 
            text="  📊 Ban Suggestions  ",
            font=("Segoe UI", 12, "bold"),
            bg=self.colors['bg_primary'],
            fg=self.colors['text_light'],
            relief=tk.RIDGE,
            borderwidth=2
        )
        results_frame.pack(fill=tk.BOTH, expand=True, padx=15, pady=10)
        
        # Store for later use
        self.results_frame = results_frame
        
        # Info bar
        info_frame = tk.Frame(results_frame, bg=self.colors['bg_secondary'])
        info_frame.pack(fill=tk.X, padx=5, pady=5)
        
        # Map info
        self.map_label = tk.Label(
            info_frame,
            text="🗺️ Map: Not detected",
            font=("Segoe UI", 12, "bold"),
            bg=self.colors['bg_secondary'],
            fg=self.colors['success'],
            anchor='w'
        )
        self.map_label.pack(side=tk.LEFT, padx=10, pady=5)
        
        # Team picks info
        self.team_label = tk.Label(
            info_frame,
            text="👥 Team: None",
            font=("Segoe UI", 11),
            bg=self.colors['bg_secondary'],
            fg=self.colors['text_dim'],
            anchor='w'
        )
        self.team_label.pack(side=tk.LEFT, padx=10, pady=5)
        
        # Suggestions grid frame
        self.suggestions_grid = tk.Frame(results_frame, bg=self.colors['bg_secondary'])
        self.suggestions_grid.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        
        initial_label = tk.Label(
            self.suggestions_grid,
            text="Click 'Capture & Analyze Screen' to get ban suggestions.",
            font=("Arial", 11),
            bg=self.colors['bg_secondary'],
            fg=self.colors['text_dim']
        )
        initial_label.pack(pady=20)
        
        # Keep reference for legacy compatibility
        self.suggestions_text = None
    
    def create_log_frame(self):
        """Create log/console frame"""
        log_frame = tk.LabelFrame(
            self.root, 
            text="  📝 Log  ",
            font=("Segoe UI", 11, "bold"),
            bg=self.colors['bg_primary'],
            fg=self.colors['text_light'],
            relief=tk.RIDGE,
            borderwidth=2
        )
        log_frame.pack(fill=tk.X, padx=15, pady=5)
        
        self.log_text = scrolledtext.ScrolledText(
            log_frame,
            height=6,
            font=("Consolas", 9),
            wrap=tk.WORD,
            bg=self.colors['bg_secondary'],
            fg=self.colors['text_dim'],
            insertbackground=self.colors['text_light'],
            relief=tk.FLAT,
            padx=5,
            pady=5
        )
        self.log_text.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
        self.log_text.config(state=tk.DISABLED)
    
    def create_status_bar(self):
        """Create status bar"""
        status_frame = tk.Frame(self.root, bg=self.colors['bg_secondary'])
        status_frame.pack(fill=tk.X, side=tk.BOTTOM)
        
        self.status_label = tk.Label(
            status_frame,
            text="✓ Ready",
            relief=tk.FLAT,
            anchor=tk.W,
            font=("Segoe UI", 10),
            bg=self.colors['bg_secondary'],
            fg=self.colors['success'],
            padx=10,
            pady=8
        )
        self.status_label.pack(fill=tk.X)
    
    def style_ui(self):
        """Apply custom styling"""
        style = ttk.Style()
        style.theme_use('clam')
        
        # Configure ttk styles for better visibility
        style.configure('TCombobox', 
                       fieldbackground='#2a2f4a',
                       background='#2a2f4a',
                       foreground='#ffffff',
                       arrowcolor=self.colors['accent'],
                       bordercolor=self.colors['accent'],
                       lightcolor='#2a2f4a',
                       darkcolor='#2a2f4a',
                       borderwidth=2,
                       relief='solid')
        
        style.map('TCombobox',
                 fieldbackground=[('readonly', '#2a2f4a')],
                 selectbackground=[('readonly', self.colors['accent'])],
                 selectforeground=[('readonly', '#ffffff')])
        
        # Set window to center of screen
        self.root.update_idletasks()
        width = self.root.winfo_width()
        height = self.root.winfo_height()
        x = (self.root.winfo_screenwidth() // 2) - (width // 2)
        y = (self.root.winfo_screenheight() // 2) - (height // 2)
        self.root.geometry(f'{width}x{height}+{x}+{y}')
    
    def log(self, message):
        """Add message to log"""
        timestamp = datetime.now().strftime("%H:%M:%S")
        log_message = f"[{timestamp}] {message}\n"
        
        self.log_text.config(state=tk.NORMAL)
        self.log_text.insert(tk.END, log_message)
        self.log_text.see(tk.END)
        self.log_text.config(state=tk.DISABLED)
        
        print(log_message.strip())
    
    def update_status(self, status, status_type='info'):
        """Update status bar"""
        # Add icon based on status type
        icons = {
            'info': '🔵',
            'success': '✓',
            'warning': '⚠️',
            'error': '❌',
            'loading': '⏳'
        }
        colors = {
            'info': self.colors['text_light'],
            'success': self.colors['success'],
            'warning': self.colors['warning'],
            'error': self.colors['accent'],
            'loading': self.colors['text_dim']
        }
        icon = icons.get(status_type, '🔵')
        color = colors.get(status_type, self.colors['text_light'])
        
        self.status_label.config(text=f"{icon} {status}", fg=color)
        self.root.update_idletasks()
    
    def _on_comp_number_change(self, *args):
        """Handle competitive number change"""
        comp_num = self.comp_number_var.get().strip()
        if comp_num:  # Only update if not empty
            self.config.set_competitive_number(comp_num)
            role_queue = ROLE_QUEUES.get(self.role_queue_var.get(), self.config.get_role_queue())
            # Keep fetcher settings in sync, but role queue comes from the queue dropdown.
            self.winrate_fetcher.update_settings(
                platform=self.platform_var.get(),
                region=self.region_var.get(),
                tier=self.tier_var.get(),
                role_queue=role_queue,
                competitive_number=comp_num,
            )
    
    def on_settings_changed(self, event=None):
        """Handle settings change"""
        # Update config
        self.config.set_platform(self.platform_var.get())
        self.config.set_region(self.region_var.get())
        self.config.set_tier(self.tier_var.get())
        selected_role_queue = ROLE_QUEUES.get(self.role_queue_var.get(), self.config.get_role_queue())
        self.config.set_role_queue(selected_role_queue)
        comp_num = self.comp_number_var.get().strip()
        if not comp_num:
            comp_num = "1"
            self.comp_number_var.set(comp_num)
        self.config.set_competitive_number(comp_num)
        self.config.set_map_selection(self.map_selection_var.get())
        
        # Update fetcher
        self.winrate_fetcher.update_settings(
            platform=self.platform_var.get(),
            region=self.region_var.get(),
            tier=self.tier_var.get(),
            role_queue=selected_role_queue,
            competitive_number=comp_num,
        )

        # If the user switches to manual map mode, drop any queued auto-analysis work.
        if not self._is_auto_map_mode():
            if self.auto_debounce_job:
                self.root.after_cancel(self.auto_debounce_job)
                self.auto_debounce_job = None
            self.auto_pending_screenshot = None
            self.auto_pending_signature = None
        
        self.log("Settings updated")
    
    def analyze_screen(self):
        """Main analysis function"""
        self._start_analysis(auto_trigger=False)

    def _is_auto_map_mode(self):
        """Return True when map selection is set to Auto-detect."""
        selected_map = self.map_selection_var.get()
        return not selected_map or selected_map == "Auto"

    def _start_analysis(self, auto_trigger=False, pre_captured_map_region=None):
        """Start analysis if one is not already running."""
        if self.is_analyzing:
            if not auto_trigger:
                self.log("Analysis already in progress...")
            return

        # Run analysis in background thread
        thread = threading.Thread(
            target=self._analyze_screen_thread,
            args=(auto_trigger, pre_captured_map_region)
        )
        thread.daemon = True
        thread.start()

    def _analyze_screen_thread(self, auto_trigger=False, pre_captured_map_region=None):
        """Background thread for screen analysis"""
        self.is_analyzing = True
        self.analyze_button.config(state=tk.DISABLED)
        
        try:
            # Initialize OCR if not done yet
            if self.image_analyzer is None:
                self.update_status("Initializing OCR engine (first time only)...", 'loading')
                self.log("Initializing OCR engine...")
                self.image_analyzer = ImageAnalyzer()
            
            map_region = None
            selected_map = self.map_selection_var.get()
            if not self._is_auto_map_mode():
                map_name = selected_map
                self.log(f"Using selected map (manual mode): {map_name}")
            else:
                self.update_status("Capturing map region...", 'loading')
                self.log("Capturing map region...")

                # Reuse pre-captured map region from heartbeat when available.
                map_region = pre_captured_map_region or self.screen_capture.capture_map_region(allow_fallback=False)
                self.screen_capture.save_screenshot(map_region, "latest_map_region.png")

                # Save map region for debugging
                self.screen_capture.save_screenshot(map_region, "map_region.png")

                map_region_signature = hashlib.blake2b(
                    map_region.convert("L").resize((48, 12)).tobytes(),
                    digest_size=16
                ).hexdigest()

                should_run_ocr = True
                if auto_trigger and self.last_map and self.last_map_region_signature == map_region_signature:
                    map_name = self.last_map
                    should_run_ocr = False
                    self.log(f"Map region unchanged; reusing map: {map_name}")
                else:
                    # Detect map name only when region changed or no cached map exists.
                    self.update_status("Detecting map...", 'loading')
                    self.log("Detecting map name...")
                    map_name = self.image_analyzer.detect_map_name(map_region)

                if should_run_ocr:
                    self.last_map_region_signature = map_region_signature

                if not map_name:
                    self.log("⚠️ Could not detect map name. Make sure you're in the ban screen.")
                    self.log("   Check screenshots/map_region.png to see what was captured")
                    self.update_status("Map detection failed", 'warning')
                    return
            
            self.log(f"✓ Detected map: {map_name}")
            self.last_map = map_name
            
            # Detect team picks - TEMPORARILY DISABLED
            # The template matching needs refinement to only match the 5 large portraits
            # For now, we'll show all heroes so you can see the best bans visually
            self.update_status("Analyzing threat levels...", 'loading')
            team_picks = []  # Disabled: self.image_analyzer.detect_picked_heroes_advanced(team_region)
            # team_region capture is disabled for now (map-only capture mode).
            # self.screen_capture.save_screenshot(team_region, "team_region.png")
            
            self.log(f"✓ Detected {len(team_picks)} team picks: {', '.join(team_picks) if team_picks else 'None'}")
            
            # Fetch hero statistics
            self.update_status("Fetching hero statistics...", 'loading')
            self.log(f"Fetching hero statistics for {map_name}...")
            hero_stats = self.winrate_fetcher.fetch_hero_stats(map_name)
            
            if not hero_stats:
                self.log("⚠️ Could not fetch hero statistics. Using mock data.")
            else:
                self.log(f"✓ Fetched stats for {len(hero_stats)} heroes")
            
            # Generate ban suggestions
            self.update_status("Generating suggestions...", 'loading')
            self.log("Generating ban suggestions based on threat score...")
            suggestions = self.ban_suggester.suggest_bans(
                hero_stats, 
                team_picks,
                num_suggestions=9,
                use_threat_score=True
            )
            
            self.last_suggestions = suggestions
            
            # Update UI
            self.root.after(0, self._update_results_ui, map_name, team_picks, suggestions)
            
            self.log(f"✓ Analysis complete! {len(suggestions)} suggestions generated")
            self.update_status("Analysis complete", 'success')
            
        except Exception as e:
            self.log(f"❌ Error during analysis: {str(e)}")
            self.update_status("Analysis failed", 'error')
            if not auto_trigger:
                self.root.after(0, messagebox.showerror, "Error", f"Analysis failed:\n{str(e)}")
        
        finally:
            self.is_analyzing = False
            self.analyze_button.config(state=tk.NORMAL)
            if auto_trigger:
                self.auto_last_analysis_ts = time.time()

    def _get_auto_interval_seconds(self):
        """Read and clamp interval from UI/config."""
        try:
            interval = int(self.auto_interval_var.get())
        except (TypeError, ValueError):
            interval = self.config.get_auto_capture_interval()
        return max(3, min(interval, 300))

    def _on_auto_interval_change(self, *args):
        """Persist minimum gap between auto analyses."""
        interval = self._get_auto_interval_seconds()
        self.config.set_auto_capture_interval(interval)
        if self.auto_interval_var.get() != str(interval):
            self.auto_interval_var.set(str(interval))
            return

    def on_auto_capture_toggle(self):
        """Enable or disable periodic auto-capture."""
        enabled = bool(self.auto_capture_var.get())
        self.config.set_auto_capture_enabled(enabled)

        if enabled:
            self.log(
                f"Auto-capture enabled (heartbeat {self.auto_heartbeat_seconds}s, min analyze gap {self._get_auto_interval_seconds()}s)"
            )
            self.update_status("Auto-capture enabled", 'info')
            self._schedule_next_auto_capture(delay_ms=250)
        else:
            if self.auto_capture_job:
                self.root.after_cancel(self.auto_capture_job)
                self.auto_capture_job = None
            if self.auto_debounce_job:
                self.root.after_cancel(self.auto_debounce_job)
                self.auto_debounce_job = None
            self.auto_pending_screenshot = None
            self.auto_pending_signature = None
            self.log("Auto-capture disabled")
            self.update_status("Ready", 'success')

    def _schedule_next_auto_capture(self, delay_ms=None):
        """Schedule the next auto heartbeat tick."""
        if self.auto_capture_job:
            self.root.after_cancel(self.auto_capture_job)
            self.auto_capture_job = None

        if not self.auto_capture_var.get():
            return

        interval_ms = delay_ms if delay_ms is not None else self.auto_heartbeat_seconds * 1000
        self.auto_capture_job = self.root.after(interval_ms, self._auto_capture_tick)

    def _build_screen_signature(self, map_region):
        """Build a compact signature from map region to detect visual changes."""
        map_region = map_region.convert("L").resize((48, 12))

        # Team-region signature intentionally disabled for later use.
        # team_region = self.screen_capture.get_team_selection_region(full_game_image).convert("L").resize((24, 60))
        # digest = hashlib.blake2b(map_region.tobytes() + team_region.tobytes(), digest_size=16)
        # For now we use map-only signature.
        digest = hashlib.blake2b(map_region.tobytes(), digest_size=16)
        return digest.hexdigest()

    def _queue_debounced_auto_analysis(self, signature, map_region):
        """Debounce quick visual changes before running full analysis."""
        self.auto_pending_signature = signature
        self.auto_pending_screenshot = map_region

        if self.auto_debounce_job:
            self.root.after_cancel(self.auto_debounce_job)
            self.auto_debounce_job = None

        self.auto_debounce_job = self.root.after(self.auto_debounce_ms, self._run_debounced_auto_analysis)

    def _run_debounced_auto_analysis(self):
        """Execute debounced auto-analysis while respecting the configured min interval."""
        self.auto_debounce_job = None
        if not self.auto_capture_var.get() or self.auto_pending_screenshot is None:
            return

        min_interval = self._get_auto_interval_seconds()
        elapsed = time.time() - self.auto_last_analysis_ts
        if elapsed < min_interval:
            remaining_ms = int((min_interval - elapsed) * 1000)
            self.auto_debounce_job = self.root.after(max(200, remaining_ms), self._run_debounced_auto_analysis)
            return

        pending_map_region = self.auto_pending_screenshot
        pending_signature = self.auto_pending_signature
        self.auto_pending_screenshot = None
        self.auto_pending_signature = None

        self._start_analysis(auto_trigger=True, pre_captured_map_region=pending_map_region)
        self.auto_last_signature = pending_signature

    def _auto_capture_tick(self):
        """Heartbeat that checks for UI changes and triggers analysis only when needed."""
        self.auto_capture_job = None
        if not self.auto_capture_var.get():
            return

        if self.is_analyzing:
            self._schedule_next_auto_capture()
            return

        # Manual map mode does not capture or auto-refresh.
        if not self._is_auto_map_mode():
            if self.auto_pending_screenshot is not None or self.auto_pending_signature is not None:
                self.auto_pending_screenshot = None
                self.auto_pending_signature = None
            self._schedule_next_auto_capture()
            return

        try:
            map_region = self.screen_capture.capture_map_region(allow_fallback=False)
            signature = self._build_screen_signature(map_region)
            if signature != self.auto_last_signature:
                self._queue_debounced_auto_analysis(signature, map_region)
        except Exception as e:
            self.log(f"⚠️ Auto heartbeat failed: {e}")

        self._schedule_next_auto_capture()
    
    def _update_results_ui(self, map_name, team_picks, suggestions):
        """Update results UI with analysis data including hero portraits"""
        # Update map label
        self.map_label.config(text=f"🗺️ Map: {map_name}", fg=self.colors['success'])
        
        # Update team picks label
        if team_picks:
            team_text = f"👥 Team: {', '.join(team_picks)}"
        else:
            team_text = "👥 Team: None detected"
        self.team_label.config(text=team_text, fg=self.colors['text_dim'])
        
        # Clear previous suggestions
        for widget in self.suggestions_grid.winfo_children():
            widget.destroy()
        
        if suggestions:
            # Create a grid for compact display (3 columns, 3 rows = 9 heroes)
            for i, (hero_name, stats, reason) in enumerate(suggestions):
                # Calculate position for 3-column layout
                row = i // 3
                col = i % 3
                
                # Create card frame
                card = tk.Frame(
                    self.suggestions_grid,
                    bg=self.colors['bg_secondary'],
                    relief='raised',
                    bd=2,
                    highlightbackground=self.colors['accent'],
                    highlightthickness=1
                )
                card.grid(row=row, column=col, padx=5, pady=5, sticky='nsew')
                
                # Content frame (image + text)
                content = tk.Frame(card, bg=self.colors['bg_secondary'])
                content.pack(fill='both', expand=True, padx=5, pady=5)
                
                # Load and display hero portrait
                portrait_path = hero_data.get_portrait_path(hero_name)
                
                if portrait_path and os.path.exists(portrait_path):
                    try:
                        img = Image.open(portrait_path)
                        img.thumbnail((65, 65), Image.Resampling.LANCZOS)
                        photo = ImageTk.PhotoImage(img)
                        
                        portrait_label = tk.Label(
                            content,
                            image=photo,
                            bg=self.colors['bg_secondary'],
                            relief='raised'
                        )
                        portrait_label.image = photo
                        portrait_label.pack(side='left', padx=8, pady=5)
                    except:
                        pass
                
                # Text info frame
                text_frame = tk.Frame(content, bg=self.colors['bg_secondary'])
                text_frame.pack(side='left', fill='both', expand=True, padx=5)
                
                # Hero name with rank
                rank_text = f"#{i+1} {hero_name}"
                name_label = tk.Label(
                    text_frame,
                    text=rank_text,
                    font=("Arial", 12, "bold"),
                    bg=self.colors['bg_secondary'],
                    fg=self.colors['accent'],
                    anchor='w'
                )
                name_label.pack(anchor='w')
                
                # Stats on one line
                wr = stats.get('winrate', 0)
                pr = stats.get('pickrate', 0)
                threat = stats.get('threat_score', 0)
                
                stats_text = f"WR: {wr:.1f}% | PR: {pr:.1f}% | T: {threat:.1f}"
                stats_label = tk.Label(
                    text_frame,
                    text=stats_text,
                    font=("Arial", 9),
                    bg=self.colors['bg_secondary'],
                    fg='#ffaa00',
                    anchor='w'
                )
                stats_label.pack(anchor='w')
            
            # Configure grid weights for even distribution
            self.suggestions_grid.columnconfigure(0, weight=1)
            self.suggestions_grid.columnconfigure(1, weight=1)
            self.suggestions_grid.columnconfigure(2, weight=1)
        else:
            no_suggestions = tk.Label(
                self.suggestions_grid,
                text="No suggestions available.",
                font=("Arial", 12),
                bg=self.colors['bg_secondary'],
                fg=self.colors['text_dim']
            )
            no_suggestions.pack(pady=20)
    
    def clear_results(self):
        """Clear all results"""
        self.map_label.config(text="🗺️ Map: Not detected", fg=self.colors['text_dim'])
        self.team_label.config(text="👥 Team Picks: None detected", fg=self.colors['text_dim'])
        
        # Clear suggestions frame
        for widget in self.suggestions_grid.winfo_children():
            widget.destroy()
        
        initial_label = tk.Label(
            self.suggestions_grid,
            text="Click 'Capture & Analyze Screen' to get ban suggestions.",
            font=("Arial", 11),
            bg=self.colors['bg_secondary'],
            fg=self.colors['text_dim']
        )
        initial_label.pack(pady=20)
        
        self.last_map = None
        self.last_suggestions = []
        
        self.log("Results cleared")
        self.update_status("Ready", 'success')


def main():
    """Main entry point"""
    configure_windows_dpi_awareness()
    root = tk.Tk()
    apply_windows_tk_scaling(root)
    app = OverwatchBanHelperApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
