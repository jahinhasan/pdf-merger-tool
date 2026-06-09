import os
import sys
import threading
from tkinter import messagebox, filedialog, ttk
import tkinter as tk
from pypdf import PdfReader, PdfWriter, PdfMerger

# Premium Colors & Styling
BG_DARK = "#0f172a"      # slate 900
BG_CARD = "#1e293b"      # slate 800
ACCENT_BLUE = "#3b82f6"  # blue 500
ACCENT_GREEN = "#10b981" # emerald 500
ACCENT_RED = "#ef4444"   # red 500
TEXT_WHITE = "#f8fafc"   # slate 50
TEXT_MUTED = "#94a3b8"   # slate 400
BORDER_COLOR = "#334155" # slate 700

class HoverButton(tk.Button):
    def __init__(self, master, active_bg=ACCENT_BLUE, normal_bg=ACCENT_BLUE, **kw):
        super().__init__(master, **kw)
        self.normal_bg = normal_bg
        self.active_bg = active_bg
        self.config(
            bg=self.normal_bg,
            fg=TEXT_WHITE,
            activebackground=self.active_bg,
            activeforeground=TEXT_WHITE,
            bd=0,
            relief="flat",
            cursor="hand2",
            font=("Segoe UI", 10, "bold"),
            padx=10,
            pady=6
        )
        self.bind("<Enter>", self.on_enter)
        self.bind("<Leave>", self.on_leave)

    def on_enter(self, e):
        self.config(bg=self.active_bg)

    def on_leave(self, e):
        self.config(bg=self.normal_bg)

class PDFMergerApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Antigravity PDF Tool Suite")
        self.root.geometry("850x650")
        self.root.configure(bg=BG_DARK)
        self.root.resizable(True, True)

        self.pdf_list = [] # List of tuples: (file_path, page_range)

        # Style configurations
        self.setup_styles()
        
        # Main Layout
        self.build_ui()
        
        # Initialize default state
        self.log_message("Welcome to Antigravity PDF Tool Suite. Add PDF files to begin.")

    def setup_styles(self):
        style = ttk.Style()
        style.theme_use("clam")
        
        # Configure Notebook/Tabs
        style.configure("TNotebook", background=BG_DARK, borderwidth=0)
        style.configure("TNotebook.Tab", background=BG_CARD, foreground=TEXT_MUTED, borderwidth=0, padding=[15, 6], font=("Segoe UI", 10, "bold"))
        style.map("TNotebook.Tab", background=[("selected", ACCENT_BLUE)], foreground=[("selected", TEXT_WHITE)])
        
        # Scrollbars
        style.configure("Vertical.TScrollbar", background=BG_CARD, bordercolor=BORDER_COLOR, arrowcolor=TEXT_WHITE, troughcolor=BG_DARK)
        
        # Progressbar
        style.configure("TProgressbar", thickness=15, troughcolor=BG_CARD, bordercolor=BORDER_COLOR, background=ACCENT_BLUE)

    def build_ui(self):
        # Header Banner
        header = tk.Frame(self.root, bg=BG_CARD, height=60)
        header.pack(fill=tk.X, side=tk.TOP)
        header.pack_propagate(False)
        
        title_label = tk.Label(header, text="ANTIGRAVITY PDF TOOL SUITE", font=("Segoe UI", 14, "bold"), fg=TEXT_WHITE, bg=BG_CARD)
        title_label.pack(side=tk.LEFT, padx=20, pady=15)
        
        subtitle = tk.Label(header, text="Merge, Split, Rotate & Protect PDFs", font=("Segoe UI", 9, "italic"), fg=TEXT_MUTED, bg=BG_CARD)
        subtitle.pack(side=tk.RIGHT, padx=20, pady=20)

        # Main Workspace Container
        workspace = tk.Frame(self.root, bg=BG_DARK)
        workspace.pack(fill=tk.BOTH, expand=True, padx=15, pady=10)

        # Notebook for Tabs
        self.notebook = ttk.Notebook(workspace)
        self.notebook.pack(fill=tk.BOTH, expand=True)

        # Create Tab Frames
        self.merge_tab = tk.Frame(self.notebook, bg=BG_DARK)
        self.split_tab = tk.Frame(self.notebook, bg=BG_DARK)
        self.rotate_tab = tk.Frame(self.notebook, bg=BG_DARK)
        self.encrypt_tab = tk.Frame(self.notebook, bg=BG_DARK)

        self.notebook.add(self.merge_tab, text="Merge & Reorder")
        self.notebook.add(self.split_tab, text="Split & Extract")
        self.notebook.add(self.rotate_tab, text="Rotate Pages")
        self.notebook.add(self.encrypt_tab, text="Encrypt & Password")

        # Build each tab
        self.build_merge_tab()
        self.build_split_tab()
        self.build_rotate_tab()
        self.build_encrypt_tab()

        # Footer Frame (Status logs and progress bar)
        footer = tk.Frame(self.root, bg=BG_CARD, height=120)
        footer.pack(fill=tk.X, side=tk.BOTTOM)
        footer.pack_propagate(False)

        # Log Window
        log_frame = tk.Frame(footer, bg=BG_CARD)
        log_frame.pack(fill=tk.BOTH, expand=True, padx=15, pady=(5, 5))
        
        self.log_text = tk.Text(log_frame, height=3, bg=BG_DARK, fg=TEXT_MUTED, bd=0, font=("Consolas", 9), relief="flat")
        self.log_text.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        
        scrollbar = ttk.Scrollbar(log_frame, orient=tk.VERTICAL, command=self.log_text.yview)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        self.log_text.config(yscrollcommand=scrollbar.set)
        
        # Progress Bar
        self.progress = ttk.Progressbar(footer, mode="determinate")
        self.progress.pack(fill=tk.X, side=tk.BOTTOM, padx=15, pady=(0, 8))

    def log_message(self, message):
        self.log_text.config(state=tk.NORMAL)
        self.log_text.insert(tk.END, f">> {message}\n")
        self.log_text.see(tk.END)
        self.log_text.config(state=tk.DISABLED)

    # ------------------ MERGE TAB IMPLEMENTATION ------------------
    def build_merge_tab(self):
        # Left Panel - File list
        left_panel = tk.Frame(self.merge_tab, bg=BG_DARK)
        left_panel.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(5, 10), pady=10)

        list_label = tk.Label(left_panel, text="Selected PDF Files (drag to reorder not supported, use buttons):", font=("Segoe UI", 10, "bold"), fg=TEXT_WHITE, bg=BG_DARK)
        list_label.pack(anchor=tk.W, pady=(0, 5))

        list_frame = tk.Frame(left_panel, bg=BG_CARD, bd=1, relief="solid", highlightbackground=BORDER_COLOR)
        list_frame.pack(fill=tk.BOTH, expand=True)

        self.file_listbox = tk.Listbox(
            list_frame, 
            bg=BG_CARD, 
            fg=TEXT_WHITE, 
            selectbackground=ACCENT_BLUE,
            selectforeground=TEXT_WHITE,
            bd=0, 
            font=("Segoe UI", 10),
            highlightthickness=0,
            selectmode=tk.SINGLE
        )
        self.file_listbox.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=5, pady=5)

        list_scroll = ttk.Scrollbar(list_frame, orient=tk.VERTICAL, command=self.file_listbox.yview)
        list_scroll.pack(side=tk.RIGHT, fill=tk.Y)
        self.file_listbox.config(yscrollcommand=list_scroll.set)

        # Right Panel - Actions & Custom ranges
        right_panel = tk.Frame(self.merge_tab, bg=BG_CARD, width=280)
        right_panel.pack(side=tk.RIGHT, fill=tk.Y, padx=(10, 5), pady=10)
        right_panel.pack_propagate(False)

        # File Operations
        lbl_actions = tk.Label(right_panel, text="File Operations", font=("Segoe UI", 11, "bold"), fg=TEXT_WHITE, bg=BG_CARD)
        lbl_actions.pack(anchor=tk.W, padx=15, pady=(15, 10))

        btn_add = HoverButton(right_panel, text="➕ Add PDF Files", normal_bg=ACCENT_BLUE, active_bg="#2563eb", command=self.add_pdfs)
        btn_add.pack(fill=tk.X, padx=15, pady=5)

        btn_remove = HoverButton(right_panel, text="➖ Remove Selected", normal_bg="#dc2626", active_bg=ACCENT_RED, command=self.remove_selected_pdf)
        btn_remove.pack(fill=tk.X, padx=15, pady=5)

        btn_clear = HoverButton(right_panel, text="🧹 Clear All", normal_bg="#4b5563", active_bg="#374151", command=self.clear_pdfs)
        btn_clear.pack(fill=tk.X, padx=15, pady=5)

        # Separator
        sep = tk.Frame(right_panel, bg=BORDER_COLOR, height=1)
        sep.pack(fill=tk.X, padx=15, pady=15)

        # Order operations
        lbl_order = tk.Label(right_panel, text="Reorder List", font=("Segoe UI", 10, "bold"), fg=TEXT_WHITE, bg=BG_CARD)
        lbl_order.pack(anchor=tk.W, padx=15, pady=(0, 5))

        order_frame = tk.Frame(right_panel, bg=BG_CARD)
        order_frame.pack(fill=tk.X, padx=15)

        btn_up = HoverButton(order_frame, text="▲ Move Up", normal_bg="#4b5563", active_bg="#374151", command=lambda: self.move_pdf(-1))
        btn_up.pack(side=tk.LEFT, fill=tk.X, expand=True, marginRight=5, padx=(0,5))
        
        btn_down = HoverButton(order_frame, text="▼ Move Down", normal_bg="#4b5563", active_bg="#374151", command=lambda: self.move_pdf(1))
        btn_down.pack(side=tk.RIGHT, fill=tk.X, expand=True, padx=(5,0))

        # Page range settings
        lbl_pages = tk.Label(right_panel, text="Set Selected Page Range\n(e.g. 1-3, 5, 7-end. Empty = All)", justify=tk.LEFT, font=("Segoe UI", 9), fg=TEXT_MUTED, bg=BG_CARD)
        lbl_pages.pack(anchor=tk.W, padx=15, pady=(15, 2))

        self.range_entry = tk.Entry(right_panel, bg=BG_DARK, fg=TEXT_WHITE, insertbackground=TEXT_WHITE, bd=1, relief="solid", highlightbackground=BORDER_COLOR, font=("Segoe UI", 10))
        self.range_entry.pack(fill=tk.X, padx=15, pady=5)
        self.range_entry.bind("<KeyRelease>", self.update_range_for_selected)
        self.file_listbox.bind("<<ListboxSelect>>", self.on_listbox_select)

        # Merge Trigger
        btn_merge = HoverButton(right_panel, text="🔗 Merge & Save PDF", normal_bg=ACCENT_GREEN, active_bg="#059669", command=self.merge_pdfs)
        btn_merge.pack(side=tk.BOTTOM, fill=tk.X, padx=15, pady=15)

    def add_pdfs(self):
        files = filedialog.askopenfilenames(
            title="Select PDF files",
            filetypes=[("PDF files", "*.pdf")]
        )
        if not files:
            return
        
        for file in files:
            name = os.path.basename(file)
            self.pdf_list.append((file, "")) # (path, range)
            self.file_listbox.insert(tk.END, f"{name}  [Pages: All]")
            self.log_message(f"Added file: {name}")

    def remove_selected_pdf(self):
        selected = self.file_listbox.curselection()
        if not selected:
            messagebox.showwarning("Warning", "Select a file from the list to remove.")
            return
        index = selected[0]
        name = os.path.basename(self.pdf_list[index][0])
        self.pdf_list.pop(index)
        self.file_listbox.delete(index)
        self.range_entry.delete(0, tk.END)
        self.log_message(f"Removed file: {name}")

    def clear_pdfs(self):
        self.pdf_list.clear()
        self.file_listbox.delete(0, tk.END)
        self.range_entry.delete(0, tk.END)
        self.log_message("Cleared file list.")

    def move_pdf(self, direction):
        selected = self.file_listbox.curselection()
        if not selected:
            return
        index = selected[0]
        new_index = index + direction
        if 0 <= new_index < len(self.pdf_list):
            # Swap items
            self.pdf_list[index], self.pdf_list[new_index] = self.pdf_list[new_index], self.pdf_list[index]
            
            # Refresh listbox
            self.file_listbox.delete(0, tk.END)
            for file_path, page_range in self.pdf_list:
                name = os.path.basename(file_path)
                display_range = page_range if page_range else "All"
                self.file_listbox.insert(tk.END, f"{name}  [Pages: {display_range}]")
            
            self.file_listbox.select_set(new_index)
            self.file_listbox.activate(new_index)
            self.on_listbox_select(None)

    def on_listbox_select(self, event):
        selected = self.file_listbox.curselection()
        if not selected:
            self.range_entry.delete(0, tk.END)
            return
        index = selected[0]
        _, page_range = self.pdf_list[index]
        self.range_entry.delete(0, tk.END)
        self.range_entry.insert(0, page_range)

    def update_range_for_selected(self, event):
        selected = self.file_listbox.curselection()
        if not selected:
            return
        index = selected[0]
        new_range = self.range_entry.get().strip()
        
        file_path, _ = self.pdf_list[index]
        self.pdf_list[index] = (file_path, new_range)
        
        # Update display text in listbox
        name = os.path.basename(file_path)
        display_range = new_range if new_range else "All"
        self.file_listbox.delete(index)
        self.file_listbox.insert(index, f"{name}  [Pages: {display_range}]")
        self.file_listbox.select_set(index)

    def parse_pages(self, range_str, total_pages):
        """Parse custom range string like '1-3, 5, 7-end' to list of indices (0-indexed)"""
        if not range_str:
            return list(range(total_pages))
            
        pages = []
        parts = range_str.split(",")
        for part in parts:
            part = part.strip().lower()
            if not part:
                continue
            if "-" in part:
                start_str, end_str = part.split("-")
                start_str = start_str.strip()
                end_str = end_str.strip()
                
                start = int(start_str) - 1 if start_str else 0
                if end_str == "end" or end_str == "all":
                    end = total_pages
                else:
                    end = int(end_str) if end_str else total_pages
                    
                pages.extend(range(max(0, start), min(total_pages, end)))
            else:
                if part == "end":
                    pages.append(total_pages - 1)
                else:
                    val = int(part) - 1
                    if 0 <= val < total_pages:
                        pages.append(val)
        return pages

    def merge_pdfs(self):
        if not self.pdf_list:
            messagebox.showwarning("Warning", "No PDF files selected to merge.")
            return
            
        save_path = filedialog.asksaveasfilename(
            title="Save Merged PDF As",
            defaultextension=".pdf",
            filetypes=[("PDF files", "*.pdf")]
        )
        if not save_path:
            return
            
        self.progress["value"] = 0
        self.log_message("Starting merge process...")
        
        def run():
            try:
                merger = PdfMerger()
                total = len(self.pdf_list)
                for idx, (path, page_range) in enumerate(self.pdf_list):
                    self.log_message(f"Processing: {os.path.basename(path)}")
                    
                    if page_range:
                        reader = PdfReader(path)
                        total_pages = len(reader.pages)
                        pages_to_include = self.parse_pages(page_range, total_pages)
                        merger.append(path, pages=pages_to_include)
                    else:
                        merger.append(path)
                        
                    progress_val = int(((idx + 1) / total) * 100)
                    self.root.after(0, self.update_progress, progress_val)
                
                merger.write(save_path)
                merger.close()
                self.log_message(f"Successfully merged into: {save_path}")
                self.root.after(0, lambda: messagebox.showinfo("Success", f"PDFs merged successfully!\n\nSaved to: {save_path}"))
            except Exception as e:
                self.log_message(f"Error merging: {str(e)}")
                self.root.after(0, lambda: messagebox.showerror("Error", f"An error occurred:\n{str(e)}"))
                
        threading.Thread(target=run, daemon=True).start()

    def update_progress(self, val):
        self.progress["value"] = val

    # ------------------ SPLIT TAB IMPLEMENTATION ------------------
    def build_split_tab(self):
        panel = tk.Frame(self.split_tab, bg=BG_CARD)
        panel.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)

        lbl = tk.Label(panel, text="Split PDF File or Extract Pages", font=("Segoe UI", 12, "bold"), fg=TEXT_WHITE, bg=BG_CARD)
        lbl.pack(anchor=tk.W, padx=20, pady=(20, 10))

        # Select file section
        select_frame = tk.Frame(panel, bg=BG_CARD)
        select_frame.pack(fill=tk.X, padx=20, pady=5)
        
        self.split_file_entry = tk.Entry(select_frame, bg=BG_DARK, fg=TEXT_WHITE, insertbackground=TEXT_WHITE, bd=1, relief="solid", highlightbackground=BORDER_COLOR, font=("Segoe UI", 10))
        self.split_file_entry.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 10), ipady=4)
        
        btn_browse = HoverButton(select_frame, text="📁 Browse PDF", normal_bg=ACCENT_BLUE, active_bg="#2563eb", command=self.browse_split_file)
        btn_browse.pack(side=tk.RIGHT)

        # Options
        lbl_opt = tk.Label(panel, text="Choose Split Method:", font=("Segoe UI", 10, "bold"), fg=TEXT_WHITE, bg=BG_CARD)
        lbl_opt.pack(anchor=tk.W, padx=20, pady=(15, 5))

        self.split_mode = tk.StringVar(value="extract")
        
        rad_extract = tk.Radiobutton(panel, text="Extract specific pages/range (e.g. 1-3, 5)", variable=self.split_mode, value="extract", bg=BG_CARD, fg=TEXT_WHITE, selectcolor=BG_DARK, font=("Segoe UI", 10), activebackground=BG_CARD, activeforeground=TEXT_WHITE)
        rad_extract.pack(anchor=tk.W, padx=35, pady=2)
        
        rad_all = tk.Radiobutton(panel, text="Extract ALL pages into individual files", variable=self.split_mode, value="all", bg=BG_CARD, fg=TEXT_WHITE, selectcolor=BG_DARK, font=("Segoe UI", 10), activebackground=BG_CARD, activeforeground=TEXT_WHITE)
        rad_all.pack(anchor=tk.W, padx=35, pady=2)

        # Page range entry
        self.split_range_frame = tk.Frame(panel, bg=BG_CARD)
        self.split_range_frame.pack(fill=tk.X, padx=20, pady=10)
        
        lbl_range = tk.Label(self.split_range_frame, text="Page Range (1-indexed):", fg=TEXT_MUTED, bg=BG_CARD, font=("Segoe UI", 10))
        lbl_range.pack(side=tk.LEFT, padx=(15, 10))
        
        self.split_range_entry = tk.Entry(self.split_range_frame, bg=BG_DARK, fg=TEXT_WHITE, insertbackground=TEXT_WHITE, bd=1, relief="solid", highlightbackground=BORDER_COLOR, font=("Segoe UI", 10), width=30)
        self.split_range_entry.pack(side=tk.LEFT, ipady=4)

        # Button trigger
        btn_split = HoverButton(panel, text="✂️ Split / Extract PDF", normal_bg=ACCENT_GREEN, active_bg="#059669", command=self.split_pdf)
        btn_split.pack(side=tk.BOTTOM, fill=tk.X, padx=20, pady=20)

    def browse_split_file(self):
        file = filedialog.askopenfilename(title="Select PDF to Split", filetypes=[("PDF files", "*.pdf")])
        if file:
            self.split_file_entry.delete(0, tk.END)
            self.split_file_entry.insert(0, file)
            self.log_message(f"Selected split target: {os.path.basename(file)}")

    def split_pdf(self):
        file_path = self.split_file_entry.get().strip()
        if not file_path or not os.path.exists(file_path):
            messagebox.showwarning("Warning", "Please select a valid PDF file.")
            return

        mode = self.split_mode.get()
        range_str = self.split_range_entry.get().strip()

        if mode == "extract" and not range_str:
            messagebox.showwarning("Warning", "Please enter a page range for extraction.")
            return

        if mode == "all":
            dest_dir = filedialog.askdirectory(title="Select Destination Folder")
            if not dest_dir:
                return
        else:
            dest_file = filedialog.asksaveasfilename(title="Save Extracted PDF As", defaultextension=".pdf", filetypes=[("PDF files", "*.pdf")])
            if not dest_file:
                return

        self.progress["value"] = 0
        self.log_message("Starting split/extraction process...")

        def run():
            try:
                reader = PdfReader(file_path)
                total_pages = len(reader.pages)
                
                if mode == "all":
                    self.log_message(f"Splitting {total_pages} pages into individual files...")
                    for i in range(total_pages):
                        writer = PdfWriter()
                        writer.add_page(reader.pages[i])
                        out_name = f"{os.path.splitext(os.path.basename(file_path))[0]}_page_{i+1}.pdf"
                        out_path = os.path.join(dest_dir, out_name)
                        with open(out_path, "wb") as f:
                            writer.write(f)
                        progress_val = int(((i + 1) / total_pages) * 100)
                        self.root.after(0, self.update_progress, progress_val)
                    self.log_message(f"Split complete. Saved files in: {dest_dir}")
                    self.root.after(0, lambda: messagebox.showinfo("Success", f"Successfully split {total_pages} pages into: {dest_dir}"))
                else:
                    pages_to_extract = self.parse_pages(range_str, total_pages)
                    if not pages_to_extract:
                        self.root.after(0, lambda: messagebox.showerror("Error", "No valid pages matching range were found."))
                        return
                        
                    writer = PdfWriter()
                    self.log_message(f"Extracting {len(pages_to_extract)} pages...")
                    for idx, page_idx in enumerate(pages_to_extract):
                        writer.add_page(reader.pages[page_idx])
                        progress_val = int(((idx + 1) / len(pages_to_extract)) * 100)
                        self.root.after(0, self.update_progress, progress_val)
                        
                    with open(dest_file, "wb") as f:
                        writer.write(f)
                    self.log_message(f"Extraction complete: {dest_file}")
                    self.root.after(0, lambda: messagebox.showinfo("Success", f"Successfully extracted pages!\n\nSaved to: {dest_file}"))
            except Exception as e:
                self.log_message(f"Error splitting: {str(e)}")
                self.root.after(0, lambda: messagebox.showerror("Error", f"An error occurred:\n{str(e)}"))

        threading.Thread(target=run, daemon=True).start()

    # ------------------ ROTATE TAB IMPLEMENTATION ------------------
    def build_rotate_tab(self):
        panel = tk.Frame(self.rotate_tab, bg=BG_CARD)
        panel.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)

        lbl = tk.Label(panel, text="Rotate PDF Pages", font=("Segoe UI", 12, "bold"), fg=TEXT_WHITE, bg=BG_CARD)
        lbl.pack(anchor=tk.W, padx=20, pady=(20, 10))

        # Select file section
        select_frame = tk.Frame(panel, bg=BG_CARD)
        select_frame.pack(fill=tk.X, padx=20, pady=5)
        
        self.rotate_file_entry = tk.Entry(select_frame, bg=BG_DARK, fg=TEXT_WHITE, insertbackground=TEXT_WHITE, bd=1, relief="solid", highlightbackground=BORDER_COLOR, font=("Segoe UI", 10))
        self.rotate_file_entry.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 10), ipady=4)
        
        btn_browse = HoverButton(select_frame, text="📁 Browse PDF", normal_bg=ACCENT_BLUE, active_bg="#2563eb", command=self.browse_rotate_file)
        btn_browse.pack(side=tk.RIGHT)

        # Settings frame
        settings = tk.Frame(panel, bg=BG_CARD)
        settings.pack(fill=tk.X, padx=20, pady=15)

        # Rotation angle
        lbl_angle = tk.Label(settings, text="Rotation Angle:", fg=TEXT_WHITE, bg=BG_CARD, font=("Segoe UI", 10, "bold"))
        lbl_angle.grid(row=0, column=0, sticky=tk.W, pady=10)

        self.rotate_angle = tk.IntVar(value=90)
        rad_90 = tk.Radiobutton(settings, text="90° Clockwise", variable=self.rotate_angle, value=90, bg=BG_CARD, fg=TEXT_WHITE, selectcolor=BG_DARK, activebackground=BG_CARD, activeforeground=TEXT_WHITE)
        rad_180 = tk.Radiobutton(settings, text="180° Flip", variable=self.rotate_angle, value=180, bg=BG_CARD, fg=TEXT_WHITE, selectcolor=BG_DARK, activebackground=BG_CARD, activeforeground=TEXT_WHITE)
        rad_270 = tk.Radiobutton(settings, text="270° Counter-Clockwise", variable=self.rotate_angle, value=270, bg=BG_CARD, fg=TEXT_WHITE, selectcolor=BG_DARK, activebackground=BG_CARD, activeforeground=TEXT_WHITE)
        
        rad_90.grid(row=0, column=1, sticky=tk.W, padx=10)
        rad_180.grid(row=0, column=2, sticky=tk.W, padx=10)
        rad_270.grid(row=0, column=3, sticky=tk.W, padx=10)

        # Rotate Target page selection
        lbl_target = tk.Label(settings, text="Target Pages (e.g. 1, 3-5 or leave empty for all):", fg=TEXT_WHITE, bg=BG_CARD, font=("Segoe UI", 10, "bold"))
        lbl_target.grid(row=1, column=0, columnspan=2, sticky=tk.W, pady=(15, 5))

        self.rotate_pages_entry = tk.Entry(settings, bg=BG_DARK, fg=TEXT_WHITE, insertbackground=TEXT_WHITE, bd=1, relief="solid", highlightbackground=BORDER_COLOR, font=("Segoe UI", 10), width=30)
        self.rotate_pages_entry.grid(row=2, column=0, columnspan=2, sticky=tk.W, ipady=4)

        # Button trigger
        btn_rotate = HoverButton(panel, text="🔄 Rotate Pages & Save", normal_bg=ACCENT_GREEN, active_bg="#059669", command=self.rotate_pdf)
        btn_rotate.pack(side=tk.BOTTOM, fill=tk.X, padx=20, pady=20)

    def browse_rotate_file(self):
        file = filedialog.askopenfilename(title="Select PDF to Rotate", filetypes=[("PDF files", "*.pdf")])
        if file:
            self.rotate_file_entry.delete(0, tk.END)
            self.rotate_file_entry.insert(0, file)
            self.log_message(f"Selected rotate target: {os.path.basename(file)}")

    def rotate_pdf(self):
        file_path = self.rotate_file_entry.get().strip()
        if not file_path or not os.path.exists(file_path):
            messagebox.showwarning("Warning", "Please select a valid PDF file.")
            return

        angle = self.rotate_angle.get()
        range_str = self.rotate_pages_entry.get().strip()

        dest_file = filedialog.asksaveasfilename(title="Save Rotated PDF As", defaultextension=".pdf", filetypes=[("PDF files", "*.pdf")])
        if not dest_file:
            return

        self.progress["value"] = 0
        self.log_message("Starting rotation process...")

        def run():
            try:
                reader = PdfReader(file_path)
                writer = PdfWriter()
                total_pages = len(reader.pages)
                
                pages_to_rotate = self.parse_pages(range_str, total_pages)
                
                self.log_message(f"Rotating pages {pages_to_rotate} by {angle} degrees...")
                
                for idx, page in enumerate(reader.pages):
                    if idx in pages_to_rotate:
                        page.rotate(angle)
                    writer.add_page(page)
                    progress_val = int(((idx + 1) / total_pages) * 100)
                    self.root.after(0, self.update_progress, progress_val)
                    
                with open(dest_file, "wb") as f:
                    writer.write(f)
                self.log_message(f"Rotation complete: {dest_file}")
                self.root.after(0, lambda: messagebox.showinfo("Success", f"Successfully rotated pages!\n\nSaved to: {dest_file}"))
            except Exception as e:
                self.log_message(f"Error rotating pages: {str(e)}")
                self.root.after(0, lambda: messagebox.showerror("Error", f"An error occurred:\n{str(e)}"))

        threading.Thread(target=run, daemon=True).start()

    # ------------------ ENCRYPT TAB IMPLEMENTATION ------------------
    def build_encrypt_tab(self):
        panel = tk.Frame(self.encrypt_tab, bg=BG_CARD)
        panel.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)

        lbl = tk.Label(panel, text="Encrypt or Decrypt PDF", font=("Segoe UI", 12, "bold"), fg=TEXT_WHITE, bg=BG_CARD)
        lbl.pack(anchor=tk.W, padx=20, pady=(20, 10))

        # Select file section
        select_frame = tk.Frame(panel, bg=BG_CARD)
        select_frame.pack(fill=tk.X, padx=20, pady=5)
        
        self.crypt_file_entry = tk.Entry(select_frame, bg=BG_DARK, fg=TEXT_WHITE, insertbackground=TEXT_WHITE, bd=1, relief="solid", highlightbackground=BORDER_COLOR, font=("Segoe UI", 10))
        self.crypt_file_entry.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 10), ipady=4)
        
        btn_browse = HoverButton(select_frame, text="📁 Browse PDF", normal_bg=ACCENT_BLUE, active_bg="#2563eb", command=self.browse_crypt_file)
        btn_browse.pack(side=tk.RIGHT)

        # Mode Selection
        self.crypt_mode = tk.StringVar(value="encrypt")
        mode_frame = tk.Frame(panel, bg=BG_CARD)
        mode_frame.pack(fill=tk.X, padx=20, pady=10)
        
        rad_enc = tk.Radiobutton(mode_frame, text="Encrypt (Add Password Protection)", variable=self.crypt_mode, value="encrypt", bg=BG_CARD, fg=TEXT_WHITE, selectcolor=BG_DARK, font=("Segoe UI", 10), activebackground=BG_CARD, activeforeground=TEXT_WHITE, command=self.on_crypt_mode_change)
        rad_enc.pack(side=tk.LEFT, padx=(15, 20))
        
        rad_dec = tk.Radiobutton(mode_frame, text="Decrypt (Remove Password)", variable=self.crypt_mode, value="decrypt", bg=BG_CARD, fg=TEXT_WHITE, selectcolor=BG_DARK, font=("Segoe UI", 10), activebackground=BG_CARD, activeforeground=TEXT_WHITE, command=self.on_crypt_mode_change)
        rad_dec.pack(side=tk.LEFT, padx=20)

        # Password Entry
        self.pass_frame = tk.Frame(panel, bg=BG_CARD)
        self.pass_frame.pack(fill=tk.X, padx=20, pady=10)
        
        self.lbl_password = tk.Label(self.pass_frame, text="Password:", fg=TEXT_WHITE, bg=BG_CARD, font=("Segoe UI", 10, "bold"), width=12, anchor=tk.W)
        self.lbl_password.pack(side=tk.LEFT, padx=(15, 10))
        
        self.crypt_password_entry = tk.Entry(self.pass_frame, show="*", bg=BG_DARK, fg=TEXT_WHITE, insertbackground=TEXT_WHITE, bd=1, relief="solid", highlightbackground=BORDER_COLOR, font=("Segoe UI", 10), width=30)
        self.crypt_password_entry.pack(side=tk.LEFT, ipady=4)

        # Button trigger
        self.btn_crypt = HoverButton(panel, text="🔒 Apply Encryption", normal_bg=ACCENT_GREEN, active_bg="#059669", command=self.process_crypt)
        self.btn_crypt.pack(side=tk.BOTTOM, fill=tk.X, padx=20, pady=20)

    def browse_crypt_file(self):
        file = filedialog.askopenfilename(title="Select PDF", filetypes=[("PDF files", "*.pdf")])
        if file:
            self.crypt_file_entry.delete(0, tk.END)
            self.crypt_file_entry.insert(0, file)
            self.log_message(f"Selected crypto target: {os.path.basename(file)}")

    def on_crypt_mode_change(self):
        mode = self.crypt_mode.get()
        if mode == "encrypt":
            self.lbl_password.config(text="Set Password:")
            self.btn_crypt.config(text="🔒 Apply Encryption", bg=ACCENT_GREEN)
        else:
            self.lbl_password.config(text="Current Password:")
            self.btn_crypt.config(text="🔓 Decrypt & Remove Password", bg=ACCENT_RED)

    def process_crypt(self):
        file_path = self.crypt_file_entry.get().strip()
        if not file_path or not os.path.exists(file_path):
            messagebox.showwarning("Warning", "Please select a valid PDF file.")
            return

        password = self.crypt_password_entry.get().strip()
        if not password:
            messagebox.showwarning("Warning", "Password cannot be empty.")
            return

        mode = self.crypt_mode.get()
        dest_file = filedialog.asksaveasfilename(title="Save PDF As", defaultextension=".pdf", filetypes=[("PDF files", "*.pdf")])
        if not dest_file:
            return

        self.progress["value"] = 0
        self.log_message(f"Starting {mode} process...")

        def run():
            try:
                reader = PdfReader(file_path)
                writer = PdfWriter()
                
                if mode == "encrypt":
                    self.log_message("Encrypting PDF pages...")
                    for idx, page in enumerate(reader.pages):
                        writer.add_page(page)
                    
                    writer.encrypt(password)
                    with open(dest_file, "wb") as f:
                        writer.write(f)
                    self.log_message(f"Encryption successful. Saved to: {dest_file}")
                    self.root.after(0, lambda: messagebox.showinfo("Success", f"PDF encrypted successfully!\n\nSaved to: {dest_file}"))
                else:
                    self.log_message("Attempting to decrypt PDF...")
                    if reader.is_encrypted:
                        res = reader.decrypt(password)
                        if res == 0:
                            self.log_message("Decryption failed. Incorrect password.")
                            self.root.after(0, lambda: messagebox.showerror("Error", "Failed to decrypt. Incorrect password."))
                            return
                    else:
                        self.log_message("Notice: PDF is not encrypted. Copying contents...")
                        
                    for idx, page in enumerate(reader.pages):
                        writer.add_page(page)
                        
                    with open(dest_file, "wb") as f:
                        writer.write(f)
                    self.log_message(f"Password removed successfully. Saved to: {dest_file}")
                    self.root.after(0, lambda: messagebox.showinfo("Success", f"Password removed successfully!\n\nSaved to: {dest_file}"))
                    
                self.root.after(0, self.update_progress, 100)
            except Exception as e:
                self.log_message(f"Error in crypto operation: {str(e)}")
                self.root.after(0, lambda: messagebox.showerror("Error", f"An error occurred:\n{str(e)}"))

        threading.Thread(target=run, daemon=True).start()

if __name__ == "__main__":
    root = tk.Tk()
    app = PDFMergerApp(root)
    root.mainloop()
