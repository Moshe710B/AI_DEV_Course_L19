"""
Main UI Control Panel
Provides graphical interface to control all agents
"""
import tkinter as tk
from tkinter import scrolledtext, messagebox
import threading
import os
import shutil
from pathlib import Path
import sys
from datetime import datetime

from agent1_email_extraction import EmailExtractionAgent
from agent2_repository_analysis import RepositoryAnalysisAgent
from agent3_llm_response import LLMResponseAgent
from agent4_draft_creation import DraftCreationAgent


class AutoGradingUI:
    """Main UI for the Auto-Grading System"""

    def __init__(self, root):
        """Initialize the UI"""
        self.root = root
        self.root.title("GitHub Exercise Auto-Grading System - Control Panel")
        self.root.geometry("800x600")
        self.root.resizable(True, True)

        self.running = False
        self.setup_ui()

    def setup_ui(self):
        """Set up the user interface"""
        # Title
        title_frame = tk.Frame(self.root, bg="#2c3e50", pady=15)
        title_frame.pack(fill=tk.X)

        title_label = tk.Label(
            title_frame,
            text="GitHub Exercise Auto-Grading System",
            font=("Arial", 18, "bold"),
            bg="#2c3e50",
            fg="white"
        )
        title_label.pack()

        subtitle_label = tk.Label(
            title_frame,
            text="Control Panel",
            font=("Arial", 12),
            bg="#2c3e50",
            fg="#ecf0f1"
        )
        subtitle_label.pack()

        # Button frame
        button_frame = tk.Frame(self.root, pady=20)
        button_frame.pack()

        # Individual agent buttons
        btn_width = 35
        btn_height = 2

        self.btn_agent1 = tk.Button(
            button_frame,
            text="Run Agent 1: Email Extraction",
            width=btn_width,
            height=btn_height,
            bg="#3498db",
            fg="white",
            font=("Arial", 10, "bold"),
            command=self.run_agent1
        )
        self.btn_agent1.pack(pady=5)

        self.btn_agent2 = tk.Button(
            button_frame,
            text="Run Agent 2: Repository Analysis",
            width=btn_width,
            height=btn_height,
            bg="#3498db",
            fg="white",
            font=("Arial", 10, "bold"),
            command=self.run_agent2
        )
        self.btn_agent2.pack(pady=5)

        self.btn_agent3 = tk.Button(
            button_frame,
            text="Run Agent 3: LLM Feedback Generation",
            width=btn_width,
            height=btn_height,
            bg="#3498db",
            fg="white",
            font=("Arial", 10, "bold"),
            command=self.run_agent3
        )
        self.btn_agent3.pack(pady=5)

        self.btn_agent4 = tk.Button(
            button_frame,
            text="Run Agent 4: Gmail Draft Creation",
            width=btn_width,
            height=btn_height,
            bg="#3498db",
            fg="white",
            font=("Arial", 10, "bold"),
            command=self.run_agent4
        )
        self.btn_agent4.pack(pady=5)

        # Separator
        separator = tk.Frame(button_frame, height=2, bg="#34495e")
        separator.pack(fill=tk.X, pady=10, padx=50)

        # Run all button
        self.btn_run_all = tk.Button(
            button_frame,
            text="Run All Agents (1 → 2 → 3 → 4)",
            width=btn_width,
            height=btn_height,
            bg="#27ae60",
            fg="white",
            font=("Arial", 11, "bold"),
            command=self.run_all_agents
        )
        self.btn_run_all.pack(pady=5)

        # Separator
        separator2 = tk.Frame(button_frame, height=2, bg="#34495e")
        separator2.pack(fill=tk.X, pady=10, padx=50)

        # Reset button
        self.btn_reset = tk.Button(
            button_frame,
            text="RESET - Clear All Data & Downloads",
            width=btn_width,
            height=btn_height,
            bg="#e74c3c",
            fg="white",
            font=("Arial", 10, "bold"),
            command=self.reset_system
        )
        self.btn_reset.pack(pady=5)

        # Terminal output
        terminal_label = tk.Label(
            self.root,
            text="Terminal Output:",
            font=("Arial", 11, "bold")
        )
        terminal_label.pack(anchor=tk.W, padx=20)

        self.terminal = scrolledtext.ScrolledText(
            self.root,
            width=90,
            height=15,
            bg="#1e1e1e",
            fg="#00ff00",
            font=("Consolas", 9),
            insertbackground="white"
        )
        self.terminal.pack(padx=20, pady=10, fill=tk.BOTH, expand=True)

        # Initial message
        self.log_message("System initialized. Ready to process submissions.", "info")

    def log_message(self, message: str, level: str = "info"):
        """
        Log message to terminal with color coding

        Args:
            message: Message to log
            level: Log level (info, success, warning, error)
        """
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        formatted_message = f"[{timestamp}] {message}\n"

        # Color coding
        if level == "success":
            color = "#00ff00"  # Green
        elif level == "warning":
            color = "#ffff00"  # Yellow
        elif level == "error":
            color = "#ff0000"  # Red
        else:
            color = "#ffffff"  # White

        self.terminal.insert(tk.END, formatted_message)
        self.terminal.see(tk.END)
        self.terminal.update()

    def disable_buttons(self):
        """Disable all buttons during execution"""
        self.btn_agent1.config(state=tk.DISABLED)
        self.btn_agent2.config(state=tk.DISABLED)
        self.btn_agent3.config(state=tk.DISABLED)
        self.btn_agent4.config(state=tk.DISABLED)
        self.btn_run_all.config(state=tk.DISABLED)
        self.btn_reset.config(state=tk.DISABLED)
        self.running = True

    def enable_buttons(self):
        """Enable all buttons after execution"""
        self.btn_agent1.config(state=tk.NORMAL)
        self.btn_agent2.config(state=tk.NORMAL)
        self.btn_agent3.config(state=tk.NORMAL)
        self.btn_agent4.config(state=tk.NORMAL)
        self.btn_run_all.config(state=tk.NORMAL)
        self.btn_reset.config(state=tk.NORMAL)
        self.running = False

    def run_agent1(self):
        """Run Agent 1: Email Extraction"""
        if self.running:
            return

        def task():
            self.disable_buttons()
            self.log_message("Starting Agent 1: Email Extraction", "info")
            try:
                agent = EmailExtractionAgent()
                success = agent.run()
                if success:
                    self.log_message("Agent 1 completed successfully", "success")
                else:
                    self.log_message("Agent 1 failed", "error")
            except Exception as e:
                self.log_message(f"Agent 1 error: {e}", "error")
            finally:
                self.enable_buttons()

        thread = threading.Thread(target=task, daemon=True)
        thread.start()

    def run_agent2(self):
        """Run Agent 2: Repository Analysis"""
        if self.running:
            return

        def task():
            self.disable_buttons()
            self.log_message("Starting Agent 2: Repository Analysis", "info")
            try:
                agent = RepositoryAnalysisAgent()
                success = agent.run()
                if success:
                    self.log_message("Agent 2 completed successfully", "success")
                else:
                    self.log_message("Agent 2 failed", "error")
            except Exception as e:
                self.log_message(f"Agent 2 error: {e}", "error")
            finally:
                self.enable_buttons()

        thread = threading.Thread(target=task, daemon=True)
        thread.start()

    def run_agent3(self):
        """Run Agent 3: LLM Response Generation"""
        if self.running:
            return

        def task():
            self.disable_buttons()
            self.log_message("Starting Agent 3: LLM Response Generation", "info")
            try:
                agent = LLMResponseAgent()
                success = agent.run()
                if success:
                    self.log_message("Agent 3 completed successfully", "success")
                else:
                    self.log_message("Agent 3 failed", "error")
            except Exception as e:
                self.log_message(f"Agent 3 error: {e}", "error")
            finally:
                self.enable_buttons()

        thread = threading.Thread(target=task, daemon=True)
        thread.start()

    def run_agent4(self):
        """Run Agent 4: Gmail Draft Creation"""
        if self.running:
            return

        def task():
            self.disable_buttons()
            self.log_message("Starting Agent 4: Gmail Draft Creation", "info")
            try:
                agent = DraftCreationAgent()
                success = agent.run()
                if success:
                    self.log_message("Agent 4 completed successfully", "success")
                else:
                    self.log_message("Agent 4 failed", "error")
            except Exception as e:
                self.log_message(f"Agent 4 error: {e}", "error")
            finally:
                self.enable_buttons()

        thread = threading.Thread(target=task, daemon=True)
        thread.start()

    def run_all_agents(self):
        """Run all agents sequentially"""
        if self.running:
            return

        def task():
            self.disable_buttons()
            self.log_message("Starting full workflow: All Agents (1 → 2 → 3 → 4)", "info")

            try:
                # Agent 1
                self.log_message("Running Agent 1: Email Extraction...", "info")
                agent1 = EmailExtractionAgent()
                if not agent1.run():
                    self.log_message("Agent 1 failed. Stopping workflow.", "error")
                    return
                self.log_message("Agent 1 completed", "success")

                # Agent 2
                self.log_message("Running Agent 2: Repository Analysis...", "info")
                agent2 = RepositoryAnalysisAgent()
                if not agent2.run():
                    self.log_message("Agent 2 failed. Stopping workflow.", "error")
                    return
                self.log_message("Agent 2 completed", "success")

                # Agent 3
                self.log_message("Running Agent 3: LLM Response Generation...", "info")
                agent3 = LLMResponseAgent()
                if not agent3.run():
                    self.log_message("Agent 3 failed. Stopping workflow.", "error")
                    return
                self.log_message("Agent 3 completed", "success")

                # Agent 4
                self.log_message("Running Agent 4: Gmail Draft Creation...", "info")
                agent4 = DraftCreationAgent()
                if not agent4.run():
                    self.log_message("Agent 4 failed. Stopping workflow.", "error")
                    return
                self.log_message("Agent 4 completed", "success")

                self.log_message("Full workflow completed successfully!", "success")

            except Exception as e:
                self.log_message(f"Workflow error: {e}", "error")
            finally:
                self.enable_buttons()

        thread = threading.Thread(target=task, daemon=True)
        thread.start()

    def reset_system(self):
        """Reset the system by deleting all data and downloads"""
        if self.running:
            return

        # Confirm with user
        result = messagebox.askyesno(
            "Confirm Reset",
            "This will delete all Excel files and downloaded repositories.\n\nAre you sure?"
        )

        if not result:
            return

        def task():
            self.disable_buttons()
            self.log_message("Starting system reset...", "warning")

            try:
                # Delete Excel files
                excel_files = [
                    'agent1_email_extraction.xlsx',
                    'agent2_repository_analysis.xlsx',
                    'agent3_llm_responses.xlsx',
                    'agent4_draft_tracking.xlsx'
                ]

                for excel_file in excel_files:
                    if os.path.exists(excel_file):
                        os.remove(excel_file)
                        self.log_message(f"Deleted: {excel_file}", "info")

                # Delete downloaded repos
                if os.path.exists('./downloaded_repos'):
                    shutil.rmtree('./downloaded_repos')
                    self.log_message("Deleted: ./downloaded_repos/", "info")

                # Optionally clear logs
                if os.path.exists('./logs'):
                    for log_file in Path('./logs').glob('*.log'):
                        try:
                            os.remove(log_file)
                            self.log_message(f"Cleared: {log_file}", "info")
                        except:
                            pass

                self.log_message("System reset completed successfully!", "success")

            except Exception as e:
                self.log_message(f"Reset error: {e}", "error")
            finally:
                self.enable_buttons()

        thread = threading.Thread(target=task, daemon=True)
        thread.start()


def main():
    """Main entry point for UI"""
    root = tk.Tk()
    app = AutoGradingUI(root)
    root.mainloop()


if __name__ == '__main__':
    main()
