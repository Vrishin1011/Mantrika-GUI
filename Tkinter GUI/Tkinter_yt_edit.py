import tkinter as tk
from tkinter import ttk
from google import genai
import os
from dotenv import load_dotenv

load_dotenv("key.env")


client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))


def main():
    app = Application()
    app.mainloop()


class Application(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Simple GenAI")

        self.columnconfigure(0, weight=1)
        self.rowconfigure(0, weight=1)

        frame = InputForm(self)
        frame.grid(row=0, column=0, sticky="nsew", padx=2, pady=2)


class InputForm(ttk.Frame):
    def __init__(self, parent):
        super().__init__(parent)

        self.columnconfigure(0, weight=1)
        self.rowconfigure(1, weight=1)

        self.entry = ttk.Entry(self)
        self.entry.grid(row=0, column=0, sticky="ew")

        self.entry.bind("<Return>", self.Gen_AI)

        self.entry_btn = ttk.Button(self, text="Add", command=self.Gen_AI)
        self.entry_btn.grid(row=0, column=1)

        self.entry_btn2 = ttk.Button(self, text="Clear", command=self.clear_list)
        self.entry_btn2.grid(row=0, column=2)

        self.text_list = tk.Text(self)
        self.text_list.grid(row=1, column=0, columnspan=3, sticky="nsew")

    def Gen_AI(self, _event=None):
        text = self.entry.get()
        if text:
            response = client.models.generate_content_stream(model="gemini-2.5-flash-lite", contents=text)               
            self.text_list.insert(tk.END, text)
            self.text_list.insert(tk.END, "\n")
            self.entry.delete(0, tk.END)
            for stream in response:
                self.text_list.insert(tk.END, stream.text)
            self.text_list.insert(tk.END, "\n\n")

            
    def clear_list(self):
        self.text_list.delete("1.0", tk.END)


if __name__ == "__main__":
    main()