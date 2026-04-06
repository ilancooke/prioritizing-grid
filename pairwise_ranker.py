#!/usr/bin/env python3
"""Pairwise Ranker

Run this script with Python 3:
    python3 pairwise_ranker.py

It loads items from a plain text file named `items.txt` in the same folder.
Each non-empty line is one item. Blank lines and duplicates are ignored.
Progress is saved automatically to `ranking_progress.json` so you can resume later.
"""

import json
import os
import random
import sys
import tkinter as tk
from tkinter import messagebox
from tkinter import ttk

PROGRESS_FILE = "ranking_progress.json"
ITEMS_FILE = "items.txt"
QUESTION_FILE = "question.txt"

FALLBACK_ITEMS = [
    "Write a clean README",
    "Build a small demo app",
    "Review the last design",
    "Test the ranking workflow",
]


class PairwiseRankerApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Pairwise Ranker")
        self.root.geometry("860x520")
        self.root.minsize(720, 420)

        self.items = []
        self.pairs = []
        self.current_index = 0
        self.actions = []
        self.loaded_progress = False
        self.question = ""

        self.left_button = None
        self.right_button = None
        self.status_label = None
        self.action_frame = None
        self.restart_button = None
        self.question_label = None

        self.load_items()
        self.setup_ui()
        self.show_current_pair()
        self.bind_keys()

    def load_items(self):
        items = []
        file_missing = False

        if os.path.exists(ITEMS_FILE):
            try:
                with open(ITEMS_FILE, "r", encoding="utf-8") as f:
                    raw_items = [line.strip() for line in f]
            except OSError as exc:
                messagebox.showerror(
                    "File Error",
                    f"Unable to read '{ITEMS_FILE}': {exc}",
                )
                sys.exit(1)
        else:
            raw_items = []
            file_missing = True

        for item in raw_items:
            if item:
                if item not in items:
                    items.append(item)

        if len(items) < 2:
            if file_missing:
                warning_text = (
                    f"Could not find '{ITEMS_FILE}'. Using a built-in sample list for testing."
                )
                messagebox.showwarning("Missing items file", warning_text)
                items = FALLBACK_ITEMS.copy()
            else:
                messagebox.showerror(
                    "Invalid items",
                    f"'{ITEMS_FILE}' must contain at least 2 unique non-empty lines.",
                )
                sys.exit(1)

        self.items = items
        self.question = self.load_question()
        self.load_progress_or_start_new()

    def load_question(self):
        if os.path.exists(QUESTION_FILE):
            try:
                with open(QUESTION_FILE, "r", encoding="utf-8") as f:
                    for line in f:
                        line = line.strip()
                        if line:
                            return line
            except OSError:
                pass
        return "Which item do you prefer?"

    def load_progress_or_start_new(self):
        if not os.path.exists(PROGRESS_FILE):
            self.start_new_session()
            return

        try:
            with open(PROGRESS_FILE, "r", encoding="utf-8") as f:
                progress = json.load(f)
        except (OSError, json.JSONDecodeError):
            self.start_new_session()
            return

        if progress.get("items") != self.items:
            messagebox.showinfo(
                "Progress Reset",
                "Saved progress does not match the current item list. Starting a new session.",
            )
            self.start_new_session()
            return

        pair_indices = progress.get("pair_indices")
        actions = progress.get("actions")
        current_index = progress.get("current_index")

        if not pair_indices or actions is None or current_index is None:
            self.start_new_session()
            return

        self.pairs = [tuple(pair) for pair in pair_indices]
        self.actions = actions
        self.current_index = current_index
        self.loaded_progress = True

    def start_new_session(self):
        self.pairs = self.create_shuffled_pairs(len(self.items))
        self.current_index = 0
        self.actions = []
        self.loaded_progress = False
        self.save_progress()

    def create_shuffled_pairs(self, item_count):
        pairs = []
        for i in range(item_count):
            for j in range(i + 1, item_count):
                pairs.append((i, j))
        random.shuffle(pairs)
        return pairs

    def setup_ui(self):
        main_frame = ttk.Frame(self.root, padding=16)
        main_frame.pack(fill=tk.BOTH, expand=True)

        title = ttk.Label(
            main_frame,
            text="Pairwise Ranking",
            font=("Segoe UI", 26, "bold"),
        )
        title.pack(anchor=tk.W, pady=(0, 8))

        self.question_label = ttk.Label(
            main_frame,
            text=self.question,
            font=("Segoe UI", 16),
            wraplength=800,
            justify=tk.CENTER,
        )
        self.question_label.pack(fill=tk.X, pady=(0, 16))

        self.status_label = ttk.Label(
            main_frame,
            text="Loading...",
            font=("Segoe UI", 12),
        )
        self.status_label.pack(anchor=tk.W, pady=(0, 16))

        choice_frame = ttk.Frame(main_frame)
        choice_frame.pack(fill=tk.BOTH, expand=True)

        self.left_button = ttk.Button(
            choice_frame,
            text="Left item",
            command=lambda: self.record_choice("left"),
        )
        self.left_button.pack(
            side=tk.LEFT,
            expand=True,
            fill=tk.BOTH,
            padx=(0, 8),
            pady=4,
        )

        self.right_button = ttk.Button(
            choice_frame,
            text="Right item",
            command=lambda: self.record_choice("right"),
        )
        self.right_button.pack(
            side=tk.LEFT,
            expand=True,
            fill=tk.BOTH,
            padx=(8, 0),
            pady=4,
        )

        self.left_button.configure(style="Choice.TButton")
        self.right_button.configure(style="Choice.TButton")

        self.action_frame = ttk.Frame(main_frame)
        self.action_frame.pack(fill=tk.X, pady=(16, 0))

        tie_button = ttk.Button(
            self.action_frame,
            text="Tie",
            command=lambda: self.record_choice("tie"),
        )
        tie_button.pack(side=tk.LEFT, padx=(0, 6))

        skip_button = ttk.Button(
            self.action_frame,
            text="Skip",
            command=lambda: self.record_choice("skip"),
        )
        skip_button.pack(side=tk.LEFT, padx=(0, 6))

        undo_button = ttk.Button(
            self.action_frame,
            text="Undo",
            command=self.undo_last_action,
        )
        undo_button.pack(side=tk.LEFT, padx=(0, 6))

        self.restart_button = ttk.Button(
            self.action_frame,
            text="Restart",
            command=self.confirm_restart,
        )
        self.restart_button.pack(side=tk.RIGHT)

        style = ttk.Style(self.root)
        style.configure(
            "Choice.TButton",
            font=("Segoe UI", 18, "bold"),
            padding=20,
            wraplength=380,
            justify=tk.CENTER,
        )

    def bind_keys(self):
        self.root.bind("<Left>", lambda event: self.record_choice("left"))
        self.root.bind("<Right>", lambda event: self.record_choice("right"))
        self.root.bind("t", lambda event: self.record_choice("tie"))
        self.root.bind("T", lambda event: self.record_choice("tie"))
        self.root.bind("<Control-z>", lambda event: self.undo_last_action())
        self.root.bind("<Command-z>", lambda event: self.undo_last_action())
        self.root.bind("<Control-Z>", lambda event: self.undo_last_action())

    def show_current_pair(self):
        if self.current_index >= len(self.pairs):
            self.show_results_screen()
            return

        left_index, right_index = self.pairs[self.current_index]
        left_text = self.items[left_index]
        right_text = self.items[right_index]

        self.left_button.configure(text=left_text)
        self.right_button.configure(text=right_text)

        completed = len(self.actions)
        total = len(self.pairs)
        self.status_label.configure(
            text=f"{completed} of {total} comparisons completed. Use arrows, T, S, or click a choice."
        )

    def record_choice(self, result):
        if self.current_index >= len(self.pairs):
            return

        if result not in {"left", "right", "tie", "skip"}:
            return

        left_index, right_index = self.pairs[self.current_index]
        action = {
            "pair": [left_index, right_index],
            "result": result,
        }
        self.actions.append(action)
        self.current_index += 1
        self.save_progress()
        self.show_current_pair()

    def undo_last_action(self):
        if not self.actions:
            messagebox.showinfo("Undo", "There is no action to undo.")
            return

        self.current_index -= 1
        self.actions.pop()
        self.save_progress()
        self.show_current_pair()

    def finish_counts(self):
        stats = {
            "wins": {i: 0 for i in range(len(self.items))},
            "losses": {i: 0 for i in range(len(self.items))},
            "ties": {i: 0 for i in range(len(self.items))},
            "skips": {i: 0 for i in range(len(self.items))},
        }

        for action in self.actions:
            left_index, right_index = action["pair"]
            result = action["result"]
            if result == "left":
                stats["wins"][left_index] += 1
                stats["losses"][right_index] += 1
            elif result == "right":
                stats["wins"][right_index] += 1
                stats["losses"][left_index] += 1
            elif result == "tie":
                stats["ties"][left_index] += 1
                stats["ties"][right_index] += 1
            elif result == "skip":
                stats["skips"][left_index] += 1
                stats["skips"][right_index] += 1

        return stats

    def show_results_screen(self):
        stats = self.finish_counts()
        item_results = []

        for idx, item in enumerate(self.items):
            wins = stats["wins"][idx]
            losses = stats["losses"][idx]
            ties = stats["ties"][idx]
            score = wins + 0.5 * ties
            item_results.append(
                {
                    "item": item,
                    "wins": wins,
                    "losses": losses,
                    "ties": ties,
                    "skips": stats["skips"][idx],
                    "score": score,
                }
            )

        item_results.sort(
            key=lambda row: (-row["score"], row["item"].lower())
        )

        result_window = tk.Toplevel(self.root)
        result_window.title("Ranking Results")
        result_window.geometry("900x560")

        header = ttk.Label(
            result_window,
            text="Ranking Results",
            font=("Segoe UI", 24, "bold"),
        )
        header.pack(pady=(16, 8))

        summary_text = (
            f"Completed {len(self.actions)} comparisons. \n"
            f"Score = wins + 0.5 * ties. Skipped pairs remain unranked."
        )
        summary = ttk.Label(
            result_window,
            text=summary_text,
            font=("Segoe UI", 12),
            justify=tk.CENTER,
        )
        summary.pack(pady=(0, 12))

        columns = ("Rank", "Item", "Wins", "Losses", "Ties", "Skips", "Score")
        tree = ttk.Treeview(
            result_window,
            columns=columns,
            show="headings",
            selectmode="none",
            height=15,
        )
        tree.pack(fill=tk.BOTH, expand=True, padx=12, pady=(0, 12))

        for col in columns:
            tree.heading(col, text=col)
            tree.column(col, anchor=tk.CENTER, width=110 if col != "Item" else 360)

        for rank, row in enumerate(item_results, start=1):
            tree.insert(
                "",
                tk.END,
                values=(
                    rank,
                    row["item"],
                    row["wins"],
                    row["losses"],
                    row["ties"],
                    row["skips"],
                    f"{row['score']:.1f}",
                ),
            )

        close_button = ttk.Button(
            result_window,
            text="Close",
            command=result_window.destroy,
        )
        close_button.pack(pady=(0, 16))

    def confirm_restart(self):
        answer = messagebox.askyesno(
            "Confirm Restart",
            "Restarting will discard saved progress. Do you want to continue?",
        )
        if answer:
            self.restart_session()

    def restart_session(self):
        try:
            if os.path.exists(PROGRESS_FILE):
                os.remove(PROGRESS_FILE)
        except OSError:
            pass
        self.start_new_session()
        self.show_current_pair()

    def save_progress(self):
        progress = {
            "items": self.items,
            "pair_indices": [list(pair) for pair in self.pairs],
            "current_index": self.current_index,
            "actions": self.actions,
        }
        try:
            with open(PROGRESS_FILE, "w", encoding="utf-8") as f:
                json.dump(progress, f, indent=2, ensure_ascii=False)
        except OSError:
            messagebox.showwarning(
                "Save Error",
                f"Unable to save progress to '{PROGRESS_FILE}'."
            )


def main():
    root = tk.Tk()
    app = PairwiseRankerApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
