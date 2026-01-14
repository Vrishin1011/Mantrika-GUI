import tkinter as tk
from tkinter import ttk
from google import genai
import os
from dotenv import load_dotenv
from tkinter import filedialog
import pdfplumber
from docx import Document
from plumber import pdf_print
from docx_trial import doc_print
import zipfile

load_dotenv("key.env")


client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))

def detect_file_type(path):
    with open(path, "rb") as f:
        header = f.read(4)

    if header.startswith(b"%PDF"):
        return "pdf"

    if zipfile.is_zipfile(path):
        with zipfile.ZipFile(path) as z:
            if "word/document.xml" in z.namelist():
                return "docx"

    return "unknown"

class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Resume Assistant")

        # Shared data
        self.resume_text = None

        self.create_widgets()
        
        self.document_text = None
        self.chat = client.chats.create(model="gemini-2.5-flash")

    def create_widgets(self):
        ttk.Button(self, text="Upload File", command=self.upload_file).pack(pady=5)
        ttk.Button(self, text="Summary", command=self.open_summary).pack(pady=5)
        ttk.Button(self, text="Chatbot", command=self.open_chatbot).pack(pady=5)
        
        self.status = ttk.Label(self, text="No document uploaded")
        self.status.pack(pady=10)
        
        
    def upload_file(self):
        file_path = filedialog.askopenfilename(
            title="Select a document",
            filetypes=[
                ("Text files", "*.txt"),
                ("PDF files", "*.pdf"),
                ("Word documents", "*.docx"),
                ("All files", "*.*")
            ]
        )
        
        if not file_path:
            return 

        file_type = detect_file_type(file_path)
        
        if file_type == "pdf":
            text = pdf_print(file_path)

        elif file_type == "docx":
            text = doc_print(file_path)

        else:
            self.status.config(text= "Unsupported file type")
            return
            
        self.document_text = text
        self.status.config(text="Document uploaded successfully")

    def open_summary(self):
        if not self.document_text:
            self.status.config(text="Upload a document first")
            return

        SummaryWindow(self, self.document_text)
        
        

    def open_chatbot(self):
        
        if not self.document_text:
            self.status.config(text="Upload a document first")
            return

        ChatbotWindow(self, self.document_text, self.chat)
        

            
class SummaryWindow(tk.Toplevel):
    def __init__(self, parent, document_text):
        super().__init__(parent)
        self.title("Summary")
        self.geometry("600x500")

        self.text = tk.Text(self, wrap="word")
        self.text.pack(expand=True, fill="both", padx=10, pady=10)
        
        self.document_text = document_text
        self.text.config(state="normal")


        summary = f"""
        Candidate Resume:
        {self.document_text}
            
        Evaluate this resume and note down the strengths of the candiate along with a summary, lisiting jobs that suit the candidate.

        """
        
        if self.document_text:   
            response = client.models.generate_content_stream(model="gemini-2.5-flash-lite", contents=summary)   
                       
            for stream in response:
                self.text.insert(tk.END, stream.text)
                
            self.text.insert(tk.END, "\n\n")
            self.text.see(tk.END)
        self.text.config(state="disabled")


class ChatbotWindow(tk.Toplevel):
    def __init__(self, parent, document_text, chat):
        super().__init__(parent)
        self.title("Resume Chatbot")
        self.geometry("600x500")

        self.document_text = document_text
        self.chat = chat

        self.chat_area = tk.Text(self, state="disabled", wrap="word")
        self.chat_area.pack(expand=True, fill="both", padx=10, pady=10)

        bottom = ttk.Frame(self)
        bottom.pack(fill="x")

        self.entry = ttk.Entry(bottom)
        self.entry.pack(side="left", expand=True, fill="x", padx=5)

        ttk.Button(bottom, text="Send", command=self.send).pack(side="right")
        self.entry.bind("<Return>", self.send)
        
        self.document_text = document_text
        
        
        

    def send(self, event= None):     
        
        text = self.entry.get().strip()
                
        if text:
            
            self._append(f"You: {text}\n")
            self.entry.delete(0, tk.END)

            if text.lower() == "exit":
                self.text_list.insert(tk.END, "Goodbye!\n")
                return
            
            prompt = f"""
            You are an AI assistant answering questions strictly based on the candidate's resume.

            Resume:
            {self.document_text}
            
            If no resume is uploaded reply only with "No resume uploaded"!

            Rules:
            - Use ONLY the resume content
            - Give information on rating the resume only if asked
            - If the answer is not found, say: "This information is not available in the resume."

            Question:
            {text}
            """

            response = self.chat.send_message(prompt)
            self._append(f"Bot: {response.text}\n\n")

    def _append(self, text):
        self.chat_area.config(state="normal")
        self.chat_area.insert(tk.END, text)
        self.chat_area.config(state="disabled")
        self.chat_area.see(tk.END)




if __name__ == "__main__":
    app = App()
    app.mainloop()
