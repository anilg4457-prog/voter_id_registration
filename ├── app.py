import tkinter as tk
from tkinter import ttk
from db import fetch_all_voters

class VoterApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title('Voter ID System')
        self.geometry('800x500')
        self.create_widgets()
        self.load_voters()

    def create_widgets(self):
        # Treeview
        self.tree = ttk.Treeview(self, columns=('voter_id','full_name','dob','gender','constituency','mobile'), show='headings')
        for col in self.tree['columns']:
            self.tree.heading(col, text=col)
            self.tree.column(col, width=120)
        self.tree.pack(fill='both', expand=True, padx=10, pady=10)

    def load_voters(self):
        for i in self.tree.get_children():
            self.tree.delete(i)
        rows = fetch_all_voters()
        for r in rows:
            self.tree.insert('', 'end', values=(r['voter_id'], r['full_name'], str(r['dob']), r['gender'], r['constituency'], r['mobile']))

if __name__ == '__main__':
    app = VoterApp()
    app.mainloop()
