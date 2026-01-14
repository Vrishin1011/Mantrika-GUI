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


def main():
    app = Application()
    app.mainloop()


class Application(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Simple Document Summary")
        
        self.geometry("650x400")   # width x height
        self.resizable(False, False)

        self.columnconfigure(0, weight=1)
        self.rowconfigure(0, weight=1)

        frame = InputForm(self)
        frame.grid(row=0, column=0, sticky="nsew", padx=2, pady=2)


class InputForm(ttk.Frame):
    def __init__(self, parent):
        super().__init__(parent)


        # self.columnconfigure(0, weight=1)
        # self.rowconfigure(1, weight=1)

        self.entry = ttk.Entry(self)
        self.entry.grid(row=0, column=0, sticky="ew")

        self.entry.bind("<Return>", self.chat_bot)

        self.entry_btn = ttk.Button(self, text="Ask", command=self.chat_bot)
        self.entry_btn.grid(row=0, column=1)

        self.entry_btn2 = ttk.Button(self, text="Clear", command=self.clear_list)
        self.entry_btn2.grid(row=0, column=2, sticky="ew")

        # self.text_list = tk.Listbox(self)
        # self.text_list.grid(row=1, column=0, columnspan=3, sticky="nsew")
        
        self.text_list = tk.Text(self, wrap="word")
        self.text_list.grid(row=2, column=0, columnspan=3, sticky="nsew")
        
        self.upload_btn = ttk.Button(self, text="Upload File", command=self.upload_file)
        self.upload_btn.grid(row=1, column=0, sticky="ew")
        
        self.summary_btn = ttk.Button(self, text="Rate Resume", command=self.Resume_AI)
        self.summary_btn.grid(row=1, column=1, sticky="ew")
        
        self.document_text = None
        self.chat = client.chats.create(model="gemini-2.5-flash")


        

    def chat_bot(self, _event=None):
        text = self.entry.get()
        
        if text:
            
            self.text_list.insert(tk.END, text)
            self.text_list.insert(tk.END, "\n")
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
            - If the answer is not found, say: "This information is not available in the resume."

            Question:
            {text}
            """

            response = self.chat.send_message(prompt)

            # Display bot response
            self.text_list.insert(tk.END, f"Bot: {response.text}\n\n")
            self.text_list.see(tk.END)
            
            
            
            
            
            # while True:
            #     cont1 = text
            #     if cont1 == 'exit':
            #         break
                                
            #     response = chat.send_message(cont1)
            #     print(response.text)
                
                        
            # self.text_list.insert(tk.END, "\n\n")
            
            # response = client.models.generate_content_stream(model="gemini-2.5-flash-lite", contents=text)               
            # self.text_list.insert(tk.END, text)
            # self.text_list.insert(tk.END, "\n")
            # self.entry.delete(0, tk.END)
            # for stream in response:
            #     self.text_list.insert(tk.END, stream.text)
            # self.text_list.insert(tk.END, "\n\n")
            
    
    def Resume_AI(self, _event=None):
        summary = f"""
            Candidate Resume:
            {self.document_text}
            
            Evaluate this resume and note down the strengths of the candiate along with a summary, lisiting jobs that suit the candidate.

            """
            
        if self.document_text:   
            response = client.models.generate_content_stream(model="gemini-2.5-flash", contents=summary)               
            for stream in response:
                self.text_list.insert(tk.END, stream.text)
            self.text_list.insert(tk.END, "\n\n")         


    # def Job_D(self, _event=None):
    #     text = self.entry.get()
    #     if text:
    #         self.entry.delete(0, tk.END)
    #         self.job_description = text
    #         self.text_list.insert(tk.END, f"Job description uploaded : {text} \n")
                
    def clear_list(self):
        self.text_list.delete("1.0", tk.END)
        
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
            return  # user cancelled

        file_type = detect_file_type(file_path)
        
        
        
        self.text_list.delete("1.0", tk.END)
        
        if file_type == "pdf":
            text = pdf_print(file_path)

        elif file_type == "docx":
            text = doc_print(file_path)

        else:
            self.text_list.insert(tk.END, "Unsupported file type\n")
            return
            
        self.text_list.insert(tk.END, f"Document {file_path} Uploaded succesfully. \nPress 'Rate Resume' to get the Resume Score \n")
        self.document_text = text
        
    
    # def file_read_AI(self):
    #     text = self.entry.get()
    #     if text:
    #         response = client.models.generate_content_stream(model="gemini-2.5-flash", contents=text)               
    #         self.text_list.insert(tk.END, text)
    #         self.text_list.insert(tk.END, "\n")
    #         self.entry.delete(0, tk.END)
    #         for stream in response:
    #             self.text_list.insert(tk.END, stream.text)
    #         self.text_list.insert(tk.END, "\n\n")



if __name__ == "__main__":
    main()