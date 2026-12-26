# venv\Lib\site-packages\flake8_ext.py
import os
import re
import subprocess
import sys
import tkinter as tk
from tkinter import messagebox


class flake8_ext:
    menudefs = [
        ('run', [
            ('Check with Flake8', '<<check-flake8>>'),
            ('Check with mypy', '<<check-mypy>>'),
            ('Format with autopep8', '<<format-autopep8>>'),
        ])
    ]

    def __init__(self, editwin):
        self.editwin = editwin
        self.win = None
        self.editwin.text.bind("<<check-mypy>>", self.check_mypy_event)

    def check_flake8_event(self, event=None):
        filename = self.editwin.io.filename
        if not filename:
            messagebox.showwarning("Flake8", "Сначала сохраните файл!", parent=self.editwin.text)
            return "break"

        self.editwin.io.save(None)
        result = subprocess.run(
            [
                sys.executable,
                "-m",
                "flake8",
                "--max-line-length=100",
                "--extend-ignore=E203",
                filename,
            ],
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
        )

        if not result.stdout:
            if self.win and tk.Toplevel.winfo_exists(self.win):
                self.win.destroy()
            messagebox.showinfo("Flake8", "Ошибок PEP 8 не найдено!", parent=self.editwin.text)
            return "break"

        short_lines = [
            line.replace(filename + ":", "Стр. ")
            for line in result.stdout.strip().splitlines()
        ]
        self._show_results_window(os.path.basename(filename), short_lines, tool_name="Flake8")
        return "break"

    def check_mypy_event(self, event=None):
        filename = self.editwin.io.filename
        if not filename:
            messagebox.showwarning("mypy", "Сначала сохраните файл!", parent=self.editwin.text)
            return "break"

        self.editwin.io.save(None)
        result = subprocess.run(
            [
                sys.executable,
                "-m",
                "mypy",
                "--ignore-missing-imports",
                "--disable-error-code",
                "annotation-unchecked",
                filename,
            ],
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
        )

        raw_lines = [
            line.strip()
            for line in (result.stdout + "\n" + result.stderr).splitlines()
            if line.strip() and not line.strip().startswith("Success:")
        ]

        if result.returncode == 0 and not raw_lines:
            if self.win and tk.Toplevel.winfo_exists(self.win):
                self.win.destroy()
            messagebox.showinfo("mypy", "Ошибок типизации не найдено!", parent=self.editwin.text)
            return "break"

        if result.returncode != 0 and not raw_lines:
            messagebox.showerror(
                "Ошибка mypy",
                result.stderr.strip() or result.stdout.strip(
                ) or f"Код возврата: {result.returncode}",
                parent=self.editwin.text,
            )
            return "break"

        short_lines = [
            line.replace(filename + ":", "Стр. ")
            for line in raw_lines
        ]
        self._show_results_window(os.path.basename(filename), short_lines, tool_name="mypy")
        return "break"

    def format_autopep8_event(self, event=None):
        filename = self.editwin.io.filename
        if not filename:
            messagebox.showwarning("Autopep8", "Сначала сохраните файл!", parent=self.editwin.text)
            return "break"

        self.editwin.io.save(None)
        res = subprocess.run(
            [
                sys.executable,
                "-m",
                "autopep8",
                "--in-place",
                "--max-line-length=100",
                "--ignore=E203",
                filename,
            ],
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
        )
        if res.returncode != 0:
            messagebox.showerror(
                "Ошибка autopep8",
                res.stderr or "Не удалось запустить autopep8",
                parent=self.editwin.text,
            )
            return "break"

        self.editwin.io.loadfile(filename)
        return "break"

    def _show_results_window(self, title_name, lines, tool_name="Flake8"):
        if self.win and tk.Toplevel.winfo_exists(self.win):
            self.win.destroy()

        self.win = tk.Toplevel(self.editwin.text)
        self.win.title(f"{tool_name} — {title_name}")
        self.win.geometry("600x250")

        lbl = tk.Label(
            self.win,
            text="Двойной клик по строке перенесет курсор к ошибке:",
            anchor="w",
            padx=10,
            pady=5,
        )
        lbl.pack(fill="x")

        listbox = tk.Listbox(self.win, font=("Consolas", 12), selectmode=tk.SINGLE)
        listbox.pack(fill="both", expand=True, padx=12, pady=(0, 10))

        for line in lines:
            listbox.insert(tk.END, line)

        def on_double_click(event):
            selection = listbox.curselection()
            if not selection:
                return

            text = listbox.get(selection[0])

            # 1. Формат Flake8: "Стр. 12:5: ..."
            match = re.search(r"\bСтр\.\s*(\d+):(\d+):", text)

            # 2. Формат mypy: "path\file.py:12:5: ..." или "path\file.py:12: ..."
            if not match:
                match = re.search(r"\.py:(\d+)(?::(\d+))?:", text)

            if match:
                line_num = int(match.group(1))
                col_num = int(match.group(2)) if match.group(2) else 1
                pos = f"{line_num}.{max(col_num - 1, 0)}"
                editor = self.editwin.text
                editor.focus_set()
                editor.mark_set("insert", pos)
                editor.see(pos)
                editor.tag_remove("sel", "1.0", "end")
                editor.tag_add("sel", f"{line_num}.0", f"{line_num}.end")

        listbox.bind("<Double-Button-1>", on_double_click)
