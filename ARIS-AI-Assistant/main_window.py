import tkinter as tk
from tkinter import ttk, messagebox
import threading
from datetime import datetime

from core.controller import AssistantController
from audio.speech_to_text import listen_once
from audio.text_to_speech import SpeechOutput
from audio.wake_word import WakeWordListener
from audio.clap_detector import ClapDetector
from services.memory_service import list_memories
from services.task_service import get_tasks, add_task, complete_task


BG = "#0b0e14"
SIDEBAR = "#111722"
CARD = "#171e2b"
INPUT = "#202938"
GOLD = "#e0b83f"
WHITE = "#f4f5f7"
MUTED = "#929bad"
GREEN = "#40cf91"
RED = "#ef6464"


class MainWindow:

    def __init__(self, root):

        self.root = root
        self.controller = AssistantController()
        self.voice = SpeechOutput()

        self.wake = None
        self.clap = None

        self.activation = tk.StringVar(value="Push-to-talk")
        self.status = tk.StringVar(value="SYSTEM ONLINE")

        self.root.title("ARIS 2.0 | Artificial Responsive Intelligent System")
        self.root.geometry("1150x750")
        self.root.minsize(900, 600)
        self.root.configure(bg=BG)

        self.build_interface()
        self.update_clock()
        self.refresh_tasks()

        self.append("ARIS", "Hello! I am ARIS. Your personal AI assistant is ready.")

    def build_interface(self):

        # MAIN LAYOUT
        main = tk.Frame(self.root, bg=BG)
        main.pack(fill="both", expand=True)

        # SIDEBAR
        sidebar = tk.Frame(main, bg=SIDEBAR, width=220)
        sidebar.pack(side="left", fill="y")
        sidebar.pack_propagate(False)

        tk.Label(
            sidebar, text="ARIS",
            bg=SIDEBAR, fg=GOLD,
            font=("Segoe UI", 30, "bold")
        ).pack(anchor="w", padx=22, pady=(25, 0))

        tk.Label(
            sidebar, text="PERSONAL AI SYSTEM",
            bg=SIDEBAR, fg=MUTED,
            font=("Segoe UI", 8, "bold")
        ).pack(anchor="w", padx=24, pady=(0, 35))

        self.sidebar_button(sidebar, "◈  Dashboard", self.dashboard)
        self.sidebar_button(sidebar, "◉  New Chat", self.new_chat)
        self.sidebar_button(sidebar, "▤  My Tasks", self.show_tasks)
        self.sidebar_button(sidebar, "◉  AI Memory", self.show_memory)
        self.sidebar_button(sidebar, "⚙  Voice Settings", self.voice_settings)

        tk.Frame(sidebar, bg="#293244", height=1).pack(
            fill="x", padx=18, pady=25
        )

        tk.Label(
            sidebar, text="SYSTEM STATUS",
            bg=SIDEBAR, fg=MUTED,
            font=("Segoe UI", 8, "bold")
        ).pack(anchor="w", padx=22)

        tk.Label(
            sidebar, text="●  Online",
            bg=SIDEBAR, fg=GREEN,
            font=("Segoe UI", 10, "bold")
        ).pack(anchor="w", padx=22, pady=10)

        # CONTENT AREA
        content = tk.Frame(main, bg=BG)
        content.pack(side="left", fill="both", expand=True)

        # TOP BAR
        top = tk.Frame(content, bg=BG)
        top.pack(fill="x", padx=28, pady=20)

        tk.Label(
            top, text="Intelligent Assistant",
            bg=BG, fg=WHITE,
            font=("Segoe UI", 19, "bold")
        ).pack(side="left")

        self.clock = tk.Label(
            top, text="",
            bg=BG, fg=GOLD,
            font=("Segoe UI", 11)
        )
        self.clock.pack(side="right")

        # STATUS CARD
        status_card = tk.Frame(content, bg=CARD)
        status_card.pack(fill="x", padx=28, pady=(0, 15))

        tk.Label(
            status_card, textvariable=self.status,
            bg=CARD, fg=GREEN,
            font=("Segoe UI", 10, "bold")
        ).pack(side="left", padx=18, pady=14)

        tk.Label(
            status_card, text="Gemini AI  |  Voice Engine  |  Local Memory",
            bg=CARD, fg=MUTED,
            font=("Segoe UI", 9)
        ).pack(side="right", padx=18)
        # Animated ARIS AI Orb
        self.orb_canvas = tk.Canvas(
    status_card,
    width=55,
    height=55,
    bg=CARD,
    highlightthickness=0
)
        self.orb_canvas.pack(side="left", padx=10)

        self.orb_angle = 0
        self.animate_orb()

        # CHAT AREA
        chat_card = tk.Frame(content, bg=CARD)
        

        chat_header = tk.Frame(chat_card, bg=CARD)
        chat_header.pack(fill="x", padx=18, pady=12)

        tk.Label(
            chat_header, text="ARIS CONVERSATION",
            bg=CARD, fg=GOLD,
            font=("Segoe UI", 11, "bold")
        ).pack(side="left")

        tk.Label(
            chat_header, text="● LIVE",
            bg=CARD, fg=GREEN,
            font=("Segoe UI", 9, "bold")
        ).pack(side="right")

        self.chat = tk.Text(
            chat_card,
            wrap="word",
            bg="#0d121b",
            fg=WHITE,
            insertbackground=GOLD,
            font=("Segoe UI", 11),
            relief="flat",
            padx=18,
            pady=15,
            spacing1=5,
            spacing3=12
        )
        self.chat.pack(fill="both", expand=True, padx=12, pady=(0, 12))

        self.chat.tag_configure("user", foreground=GOLD)
        self.chat.tag_configure("aris", foreground=GREEN)
        self.chat.tag_configure("normal", foreground=WHITE)

        self.chat.configure(state="disabled")

        # INPUT AREA
        input_area = tk.Frame(content, bg=BG)
        input_area.pack(fill="x", padx=28, pady=10, side="bottom")

        self.entry = tk.Entry(
            input_area,
            bg=INPUT,
            fg=WHITE,
            insertbackground=GOLD,
            font=("Segoe UI", 12),
            relief="flat"
        )
        self.entry.pack(side="left", fill="x", expand=True, ipady=13, padx=(0, 10))
        self.entry.bind("<Return>", lambda e: self.send_text())

        self.create_button(input_area, "SEND", self.send_text, GOLD, BG)
        self.create_button(input_area, "🎤", self.push_to_talk, CARD, WHITE)

        # QUICK ACTIONS
        quick = tk.Frame(content, bg=BG)
        quick.pack(fill="x", padx=28, pady=5, side="bottom")
        chat_card.pack(fill="both", expand=True, padx=28, pady=5)
        tk.Label(
            quick, text="QUICK ACTIONS",
            bg=BG, fg=MUTED,
            font=("Segoe UI", 8, "bold")
        ).pack(side="left", padx=(0, 12))

         

        self.create_button(
            quick, "Google Search",
            lambda: self.quick_command("Search Google for artificial intelligence"),
            CARD, WHITE
        )

        self.create_button(quick, "⏹ STOP ARIS", self.stop, "#54252b", WHITE)

    def sidebar_button(self, parent, text, command):

        button = tk.Button(
            parent,
            text=text,
            command=command,
            bg=SIDEBAR,
            fg=WHITE,
            activebackground=CARD,
            activeforeground=GOLD,
            relief="flat",
            anchor="w",
            padx=22,
            pady=13,
            font=("Segoe UI", 10)
        )
        button.pack(fill="x", padx=8, pady=2)

    def create_button(self, parent, text, command, bg, fg):

        button = tk.Button(
            parent,
            text=text,
            command=command,
            bg=bg,
            fg=fg,
            activebackground=GOLD,
            activeforeground=BG,
            relief="flat",
            padx=15,
            pady=9,
            cursor="hand2",
            font=("Segoe UI", 9, "bold")
        )
        button.pack(side="left", padx=4)

    def update_clock(self):

        now = datetime.now().strftime("%d %b %Y  |  %I:%M:%S %p")
        self.clock.config(text=now)
        self.root.after(1000, self.update_clock)
    def animate_orb(self):

        self.orb_canvas.delete("all")

        self.orb_canvas.create_oval(
        5, 5, 50, 50,
        outline="#57491e",
        width=2
    )

        self.orb_canvas.create_arc(
        5, 5, 50, 50,
        start=self.orb_angle,
        extent=100,
        style="arc",
        outline=GOLD,
        width=4
    )

        self.orb_canvas.create_arc(
        12, 12, 43, 43,
        start=-self.orb_angle,
        extent=150,
        style="arc",
        outline=GREEN,
        width=3
    )

        self.orb_canvas.create_oval(
        23, 23, 32, 32,
        fill=GOLD,
        outline=""
    )

        self.orb_angle = (self.orb_angle + 8) % 360

        self.root.after(50, self.animate_orb)    

    def append(self, speaker, text):

        self.chat.configure(state="normal")

        tag = "user" if "You" in speaker else "aris"

        self.chat.insert("end", f"\n{speaker}\n", tag)
        self.chat.insert("end", f"{text}\n", "normal")

        self.chat.see("end")
        self.chat.configure(state="disabled")

    def send_text(self):

        text = self.entry.get().strip()

        if not text:
            return

        if self.controller.stopped:
            self.controller.resume()

        self.entry.delete(0, "end")
        self.append("YOU", text)

        self.status.set("● ARIS IS THINKING")

        threading.Thread(
            target=self.process_message,
            args=(text,),
            daemon=True
        ).start()

    def process_message(self, text):

        self.root.after(
            0,
            lambda: self.status.set("● ARIS IS THINKING...")
        )

        try:
            answer = self.controller.handle(text)

        except Exception as exc:
            answer = f"Error: {exc}"

        self.root.after(
            0,
            lambda: self.show_answer(answer)
        )


    def show_answer(self, answer):

        self.append("ARIS", answer)
        self.status.set("● ARIS READY")

        threading.Thread(
            target=self.voice.speak,
            args=(answer,),
            daemon=True
        ).start()

    def quick_command(self, command):

        self.entry.delete(0, "end")
        self.entry.insert(0, command)
        self.send_text()

    def new_chat(self):

        self.chat.configure(state="normal")
        self.chat.delete("1.0", "end")
        self.chat.configure(state="disabled")

        self.append("ARIS", "New conversation started.")

    def dashboard(self):
        self.status.set("● DASHBOARD ACTIVE")

    def show_tasks(self):

        tasks = get_tasks()

        result = "\n".join(
            f"#{task['id']} - {task['title']}"
            for task in tasks
        )

        messagebox.showinfo(
            "ARIS Tasks",
            result or "No tasks available."
        )

    def refresh_tasks(self):
        pass

    def show_memory(self):

        memories = list_memories()

        result = "\n".join(
            memory["fact"] for memory in memories
        )

        messagebox.showinfo(
            "ARIS Memory",
            result or "No memories saved."
        )

    def voice_settings(self):

        window = tk.Toplevel(self.root)
        window.title("Voice Settings")
        window.geometry("350x200")
        window.configure(bg=BG)

        tk.Label(
            window, text="Activation Mode",
            bg=BG, fg=WHITE,
            font=("Segoe UI", 12, "bold")
        ).pack(pady=15)

        mode = ttk.Combobox(
            window,
            textvariable=self.activation,
            values=[
                "Push-to-talk",
                "Wake word (ARIS)",
                "Clap"
            ],
            state="readonly"
        )
        mode.pack(pady=10)

        tk.Button(
            window,
            text="Apply Activation",
            command=self.apply_activation,
            bg=GOLD,
            fg=BG
        ).pack(pady=10)

    def apply_activation(self):

        self._stop_activation()

        mode = self.activation.get()

        if mode == "Wake word (ARIS)":

            self.wake = WakeWordListener(
                lambda: self.root.after(0, self.push_to_talk)
            )
            self.wake.start()

            self.status.set("● WAKE WORD ACTIVE")

        elif mode == "Clap":

            try:
                self.clap = ClapDetector(
                    lambda: self.root.after(0, self.push_to_talk)
                )
                self.clap.start()

                self.status.set("● CLAP DETECTION ACTIVE")

            except Exception as exc:
                messagebox.showerror("Clap Error", str(exc))

        else:
            self.status.set("● PUSH-TO-TALK ACTIVE")

    def push_to_talk(self):

    # Automatically resume for a new voice command
        if self.controller.stopped:
            self.controller.resume()

        self.status.set("● ARIS IS LISTENING")

    def worker():

        try:
            heard = listen_once(
                language="en-IN",
                timeout=6,
                phrase_time_limit=10
            )
        except Exception as exc:
            heard = f"Microphone error: {exc}"

            self.root.after(0, lambda: self.voice_result(heard)
        )

    threading.Thread(target=worker, daemon=True).start()

    def voice_result(self, heard):

        self.append("YOU (VOICE)", heard)

        self.status.set("● PROCESSING")

        threading.Thread(
            target=self.process_message,
            args=(heard,),
            daemon=True
        ).start()

    def _stop_activation(self):

        if self.wake:
            self.wake.stop()
            self.wake = None

        if self.clap:
            self.clap.stop()
            self.clap = None

    def stop(self):

        self.controller.emergency_stop()
        self.voice.stop()
        self._stop_activation()

        self.status.set("● ARIS STOPPED")

        self.append(
        "ARIS",
        "Assistant stopped. Send a new command or press Push-to-Talk to continue."
    )

    def close(self):

        self._stop_activation()
        self.voice.stop()
        self.root.destroy()

    def resume(self):

        self.controller.resume()
        self.status.set("● SYSTEM ONLINE")
