import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime
from db import fetch_all_voters, insert_voter, update_voter, delete_voter, get_connection


ADMIN_USER = "admin"
ADMIN_PASS = "1234"

class VoterApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title('Voter ID System')
        self.geometry('950x650')
        self.create_widgets()
        self.load_voters()

    def create_widgets(self):
        # 🔍 Search Section
        search_frame = tk.Frame(self, bg="lightgray", pady=10)
        search_frame.pack(fill="x")

        self.search_var = tk.StringVar(value="voter_id")
        tk.Label(search_frame, text="Search By:", bg="lightgray").pack(side="left", padx=10)
        tk.Radiobutton(search_frame, text="Voter ID", variable=self.search_var, value="voter_id", bg="lightgray").pack(side="left")
        tk.Radiobutton(search_frame, text="Full Name", variable=self.search_var, value="full_name", bg="lightgray").pack(side="left")
        tk.Radiobutton(search_frame, text="Constituency", variable=self.search_var, value="constituency", bg="lightgray").pack(side="left")

        self.search_entry = tk.Entry(search_frame, width=30)
        self.search_entry.pack(side="left", padx=10)

        tk.Button(search_frame, text="Search", bg="orange", command=self.search_voter).pack(side="left", padx=5)
        tk.Button(search_frame, text="Clear Search", bg="lightblue", command=self.load_voters).pack(side="left", padx=5)

        # 🧾 Treeview
        self.tree = ttk.Treeview(self, columns=('voter_id','full_name','dob','gender','address','constituency','mobile'), show='headings')
        for col in self.tree['columns']:
            self.tree.heading(col, text=col)
            self.tree.column(col, width=130)
        self.tree.pack(fill='both', expand=True, padx=10, pady=10)

        # 🧍‍♂️ Form Frame
        frame = tk.Frame(self)
        frame.pack(fill='x', padx=10)

        labels = ['Voter ID','Full Name','DOB','Gender','Address','Constituency','Mobile']
        self.entries = {}
        for i, text in enumerate(labels):
            tk.Label(frame, text=text).grid(row=i, column=0, sticky='w', pady=2)
            ent = tk.Entry(frame, width=40)
            ent.grid(row=i, column=1, pady=2, sticky='w')
            self.entries[text] = ent

        # 🧩 Buttons
        btn_frame = tk.Frame(frame)
        btn_frame.grid(row=0, column=2, rowspan=6, padx=10)

        tk.Button(btn_frame, text='Add', command=self.add_voter).pack(fill='x', pady=2)
        tk.Button(btn_frame, text='Update', command=self.update_voter).pack(fill='x', pady=2)
        tk.Button(btn_frame, text='Delete', command=self.delete_voter).pack(fill='x', pady=2)
        tk.Button(btn_frame, text='Clear', command=self.clear_fields).pack(fill='x', pady=2)

        tk.Button(btn_frame, text='Voter Registration', bg="green", fg="white",
                  command=self.open_registration_form).pack(fill='x', pady=8)

    def get_form_data(self):
        return {k: v.get().strip() for k, v in self.entries.items()}

    def load_voters(self):
        for i in self.tree.get_children():
            self.tree.delete(i)
        rows = fetch_all_voters()
        for r in rows:
            self.tree.insert('', 'end', values=(r['voter_id'], r['full_name'], str(r['dob']),
                                                r['gender'], r['address'], r['constituency'], r['mobile']))

    def add_voter(self):
        data = self.get_form_data()
        if not data['Voter ID'] or not data['Full Name']:
            messagebox.showerror('Error','Voter ID & Name required')
            return
        ok,msg = insert_voter(data)
        if ok:
            messagebox.showinfo('Success','Voter Added')
            self.load_voters()
            self.clear_fields()
        else:
            messagebox.showerror('Error', msg)

    def update_voter(self):
        data = self.get_form_data()
        ok,msg = update_voter(data['Voter ID'], data)
        if ok:
            messagebox.showinfo('Success','Voter Updated')
            self.load_voters()
        else:
            messagebox.showerror('Error', msg)

    def delete_voter(self):
        voter_id = self.entries['Voter ID'].get().strip()
        if not voter_id:
            messagebox.showerror('Error','Enter Voter ID to delete')
            return
        if messagebox.askyesno('Confirm','Are you sure to delete?'):
            ok,msg = delete_voter(voter_id)
            if ok:
                messagebox.showinfo('Deleted','Voter Deleted')
                self.load_voters()
                self.clear_fields()
            else:
                messagebox.showerror('Error', msg)

    def clear_fields(self):
        for e in self.entries.values():
            e.delete(0,'end')

    def search_voter(self):
        key = self.search_entry.get().strip()
        field = self.search_var.get()
        if not key:
            messagebox.showwarning("Warning", "Please enter search text")
            return
        conn = get_connection()
        if not conn:
            messagebox.showerror("Error", "Database connection failed")
            return
        cur = conn.cursor(dictionary=True)
        cur.execute(f"SELECT * FROM voters WHERE {field} LIKE %s", (f"%{key}%",))
        rows = cur.fetchall()
        cur.close()
        conn.close()
        for item in self.tree.get_children():
            self.tree.delete(item)
        for row in rows:
            self.tree.insert("", "end", values=tuple(row.values()))

    # Voter Registration Window with Age Verification
    def open_registration_form(self):
        reg_win = tk.Toplevel(self)
        reg_win.title("Voter Registration Form")
        reg_win.geometry("420x480")
        reg_win.resizable(False, False)

        fields = ['Voter ID','Full Name','DOB (YYYY-MM-DD)','Gender','Address','Constituency','Mobile']
        reg_entries = {}

        for i, f in enumerate(fields):
            tk.Label(reg_win, text=f).grid(row=i, column=0, pady=8, padx=8, sticky='w')
            e = tk.Entry(reg_win, width=30)
            e.grid(row=i, column=1, pady=8, padx=8)
            reg_entries[f] = e

        reg_entries['Gender'].insert(0, 'Male')

        def calculate_age(dob_str):
            try:
                dob = datetime.strptime(dob_str, "%Y-%m-%d")
                today = datetime.today()
                age = today.year - dob.year - ((today.month, today.day) < (dob.month, dob.day))
                return age
            except ValueError:
                return None

        def register_voter():
            data = {k.replace(" (YYYY-MM-DD)", ""): v.get().strip() for k, v in reg_entries.items()}
            dob_str = reg_entries['DOB (YYYY-MM-DD)'].get().strip()

            if not data['Voter ID'] or not data['Full Name'] or not dob_str:
                messagebox.showerror("Error", "Voter ID, Full Name, and DOB required")
                return

            age = calculate_age(dob_str)
            if age is None:
                messagebox.showerror("Error", "Invalid DOB format. Use YYYY-MM-DD.")
                return
            if age < 18:
                messagebox.showwarning("Not Eligible", f"Age {age} years — below 18, not eligible to register.")
                return

            ok, msg = insert_voter(data)
            if ok:
                messagebox.showinfo("Success", f"Voter Registered Successfully! Age Verified: {age} years")
                reg_win.destroy()
                self.load_voters()
            else:
                messagebox.showerror("Error", msg)

        tk.Button(reg_win, text="Register", bg="green", fg="white",
                  width=20, command=register_voter).grid(row=len(fields), column=0, columnspan=2, pady=15)


# ⭐ Admin Login Window
def show_login():
    login_win = tk.Tk()
    login_win.title("Admin Login")
    login_win.geometry("300x180")
    login_win.resizable(False, False)

    tk.Label(login_win, text="Username").pack(pady=5)
    username_entry = tk.Entry(login_win)
    username_entry.pack(pady=5)

    tk.Label(login_win, text="Password").pack(pady=5)
    password_entry = tk.Entry(login_win, show="*")
    password_entry.pack(pady=5)

    def login():
        username = username_entry.get().strip()
        password = password_entry.get().strip()
        if username == ADMIN_USER and password == ADMIN_PASS:
            login_win.destroy()
            app = VoterApp()
            app.mainloop()
        else:
            messagebox.showerror("Error", "Invalid Username or Password")

    tk.Button(login_win, text="Login", bg="green", fg="white", command=login).pack(pady=10)
    login_win.mainloop()


if __name__ == '__main__':
    show_login()
