import tkinter as tk
from tkinter import ttk

from cowsay_utils import get_cow_list, run_cowsay


class CowsayParadeApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Cowsay Parade")
        self.geometry("900x600")

        self.cows = get_cow_list()
        self.dark_mode = True

        self.themes = {
            "dark": {"bg": "#1e1e1e", "fg": "#d4d4d4", "select_bg": "#264f78"},
            "light": {"bg": "#ffffff", "fg": "#000000", "select_bg": "#0078d7"},
        }

        top_bar = ttk.Frame(self)
        top_bar.pack(fill=tk.X, padx=5, pady=(5, 0))
        self.theme_btn = ttk.Button(
            top_bar, text="Tema Chiaro", command=self._toggle_theme
        )
        self.theme_btn.pack(side=tk.RIGHT)

        notebook = ttk.Notebook(self)
        notebook.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)

        animals_tab = self._build_animals_tab(notebook)
        parade_tab = self._build_parade_tab(notebook)

        notebook.add(animals_tab, text="Animals")
        notebook.add(parade_tab, text="Parade")

        self._apply_theme()

    def _build_animals_tab(self, parent):
        frame = ttk.Frame(parent)

        left = ttk.Frame(frame)
        left.pack(side=tk.LEFT, fill=tk.Y, padx=(5, 0), pady=5)

        msg_header = ttk.Frame(left)
        msg_header.pack(fill=tk.X)
        ttk.Label(msg_header, text="Messaggio:").pack(side=tk.LEFT)
        ttk.Button(
            msg_header, text="Cancella", width=8,
            command=self._clear_message
        ).pack(side=tk.RIGHT)

        msg_text_frame = ttk.Frame(left)
        msg_text_frame.pack(fill=tk.X, pady=(0, 5))
        msg_scroll = ttk.Scrollbar(msg_text_frame)
        msg_scroll.pack(side=tk.RIGHT, fill=tk.Y)
        self.message_entry = tk.Text(
            msg_text_frame, width=25, height=4, wrap=tk.WORD,
            yscrollcommand=msg_scroll.set
        )
        self.message_entry.pack(side=tk.LEFT, fill=tk.X, expand=True)
        msg_scroll.config(command=self.message_entry.yview)

        ttk.Label(left, text="Animals:").pack(anchor=tk.W)

        self.search_var = tk.StringVar()
        self.search_var.trace_add("write", lambda *_: self._filter_animals())
        search_entry = ttk.Entry(left, textvariable=self.search_var)
        search_entry.pack(fill=tk.X, pady=(0, 2))

        listbox_frame = ttk.Frame(left)
        listbox_frame.pack(fill=tk.BOTH, expand=True)

        scrollbar = ttk.Scrollbar(listbox_frame)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        self.animal_listbox = tk.Listbox(
            listbox_frame, width=25, yscrollcommand=scrollbar.set
        )
        self.animal_listbox.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.config(command=self.animal_listbox.yview)

        for cow in self.cows:
            self.animal_listbox.insert(tk.END, cow)

        self.animal_listbox.bind("<<ListboxSelect>>", self._on_animal_select)

        right = ttk.Frame(frame)
        right.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=5, pady=5)

        self.animal_copy_btn = ttk.Button(
            right, text="Copia",
            command=lambda: self._copy_output(self.animal_output)
        )
        self.animal_copy_btn.pack(anchor=tk.E, pady=(0, 2))

        self.animal_output = tk.Text(
            right, wrap=tk.NONE, font=("Courier", 11), state=tk.DISABLED
        )
        self.animal_output.pack(fill=tk.BOTH, expand=True)

        return frame

    def _build_parade_tab(self, parent):
        frame = ttk.Frame(parent)

        top = ttk.Frame(frame)
        top.pack(fill=tk.X, padx=5, pady=5)

        self.parade_btn = ttk.Button(
            top, text="Start Parade", command=self._run_parade
        )
        self.parade_btn.pack(side=tk.LEFT)

        ttk.Button(
            top, text="Copia",
            command=lambda: self._copy_output(self.parade_output)
        ).pack(side=tk.RIGHT)

        output_frame = ttk.Frame(frame)
        output_frame.pack(fill=tk.BOTH, expand=True, padx=5, pady=(0, 5))

        y_scroll = ttk.Scrollbar(output_frame, orient=tk.VERTICAL)
        y_scroll.pack(side=tk.RIGHT, fill=tk.Y)

        self.parade_output = tk.Text(
            output_frame,
            wrap=tk.NONE,
            font=("Courier", 11),
            state=tk.DISABLED,
            yscrollcommand=y_scroll.set,
        )
        self.parade_output.pack(fill=tk.BOTH, expand=True)
        y_scroll.config(command=self.parade_output.yview)

        return frame

    def _toggle_theme(self):
        self.dark_mode = not self.dark_mode
        self.theme_btn.config(
            text="Tema Chiaro" if self.dark_mode else "Tema Scuro"
        )
        self._apply_theme()

    def _apply_theme(self):
        t = self.themes["dark" if self.dark_mode else "light"]
        for widget in (self.animal_output, self.parade_output):
            widget.config(bg=t["bg"], fg=t["fg"], insertbackground=t["fg"])
        self.message_entry.config(bg=t["bg"], fg=t["fg"], insertbackground=t["fg"])
        self.animal_listbox.config(
            bg=t["bg"], fg=t["fg"], selectbackground=t["select_bg"]
        )

    def _filter_animals(self):
        query = self.search_var.get().lower()
        self.animal_listbox.delete(0, tk.END)
        for cow in self.cows:
            if query in cow.lower():
                self.animal_listbox.insert(tk.END, cow)

    def _copy_output(self, text_widget):
        content = text_widget.get("1.0", tk.END).rstrip()
        if content:
            self.clipboard_clear()
            self.clipboard_append(content)

    def _get_message(self):
        msg = self.message_entry.get("1.0", tk.END).strip()
        return msg if msg else None

    def _clear_message(self):
        self.message_entry.delete("1.0", tk.END)
        self._refresh_animal()

    def _refresh_animal(self):
        selection = self.animal_listbox.curselection()
        if not selection:
            return
        cow = self.animal_listbox.get(selection[0])
        output = run_cowsay(cow, self._get_message())

        self.animal_output.config(state=tk.NORMAL)
        self.animal_output.delete("1.0", tk.END)
        self.animal_output.insert(tk.END, output)
        self.animal_output.config(state=tk.DISABLED)

    def _on_animal_select(self, event):
        self._refresh_animal()

    def _run_parade(self):
        self.parade_btn.config(state=tk.DISABLED)
        self.parade_output.config(state=tk.NORMAL)
        self.parade_output.delete("1.0", tk.END)

        msg = self._get_message()
        for cow in self.cows:
            output = run_cowsay(cow, msg)
            self.parade_output.insert(tk.END, output + "\n")
            self.parade_output.see(tk.END)
            self.update_idletasks()

        self.parade_output.config(state=tk.DISABLED)
        self.parade_btn.config(state=tk.NORMAL)
