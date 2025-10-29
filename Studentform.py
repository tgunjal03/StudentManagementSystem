import tkinter as tk
from tkinter import ttk, messagebox
import data_handler

class StudentManagementApp:
    def __init__(self, master):
        self.master = master
        master.title("🎓 Student Management System")
        master.geometry("1100x650")
        master.configure(bg="#e9f2f7")

        # ttk styling
        style = ttk.Style()
        style.theme_use('clam')

        # Custom style tweaks
        style.configure("TFrame", background="#e9f2f7")
        style.configure("TLabel", background="#e9f2f7", font=("Segoe UI", 10))
        style.configure("TButton", font=("Segoe UI", 10, "bold"), padding=6)
        style.configure("Treeview.Heading", font=("Segoe UI", 10, "bold"), background="#2b5797", foreground="white")
        style.configure("Treeview", background="#fefefe", fieldbackground="#fefefe", rowheight=25)

        self.roll_var = tk.StringVar()
        self.name_var = tk.StringVar()
        self.branch_var = tk.StringVar(value="CS")
        self.year_var = tk.IntVar(value=1)
        self.phone_var = tk.StringVar()
        self.search_var = tk.StringVar()
        self.selected_student_id = None

        # Layout
        self.main_paned_window = ttk.Panedwindow(master, orient=tk.HORIZONTAL)
        self.main_paned_window.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)

        self.left_frame = ttk.Frame(self.main_paned_window, width=320, padding=15, relief=tk.RIDGE)
        self.right_frame = ttk.Frame(self.main_paned_window, padding=10, relief=tk.RIDGE)
        self.main_paned_window.add(self.left_frame, weight=1)
        self.main_paned_window.add(self.right_frame, weight=3)

        self.create_form_frame(self.left_frame)
        self.create_table_frame(self.right_frame)
        self.load_students()

    # ---------------------- FORM ----------------------
    def create_form_frame(self, frame):
        ttk.Label(frame, text="📝 Student Record Form", font=("Segoe UI", 14, "bold"), background="#e9f2f7").pack(pady=10)

        self.create_labeled_entry(frame, "Roll Number*", self.roll_var)
        self.create_labeled_entry(frame, "Full Name*", self.name_var)
        self.create_labeled_entry(frame, "Phone", self.phone_var)

        ttk.Label(frame, text="Branch").pack(anchor="w", pady=(8, 0))
        ttk.Combobox(frame, textvariable=self.branch_var, values=["CS", "IT", "EXCS", "EXTC", "BIOMED"], state="readonly").pack(fill="x", pady=2)

        ttk.Label(frame, text="Year").pack(anchor="w", pady=(8, 0))
        ttk.Spinbox(frame, from_=1, to=4, textvariable=self.year_var).pack(fill="x", pady=2)

        btn_frame = ttk.Frame(frame)
        btn_frame.pack(fill="x", pady=15)

        self.submit_btn = ttk.Button(btn_frame, text="➕ Add Student", command=self.handle_submit)
        self.submit_btn.pack(side="left", expand=True, padx=4)

        self.delete_btn = ttk.Button(btn_frame, text="🗑 Delete", command=self.delete_student_record, state=tk.DISABLED)
        self.delete_btn.pack(side="left", expand=True, padx=4)

        ttk.Button(btn_frame, text="🔄 Clear Form", command=self.clear_form).pack(side="left", expand=True, padx=4)

    def create_labeled_entry(self, parent, text, var):
        ttk.Label(parent, text=text).pack(anchor="w", pady=(6, 0))
        ttk.Entry(parent, textvariable=var).pack(fill="x", pady=2)

    # ---------------------- TABLE ----------------------
    def create_table_frame(self, frame):
        search_frame = ttk.Frame(frame)
        search_frame.pack(fill="x", pady=5)
        ttk.Label(search_frame, text="Search (Name/Roll):").pack(side="left", padx=5)
        ttk.Entry(search_frame, textvariable=self.search_var).pack(side="left", fill="x", expand=True, padx=5)
        ttk.Button(search_frame, text="🔍 Search", command=lambda: self.load_students(self.search_var.get())).pack(side="left", padx=3)
        ttk.Button(search_frame, text="❌ Clear", command=lambda: [self.search_var.set(""), self.load_students()]).pack(side="left", padx=3)

        columns = ("Roll", "Name", "Branch", "Year", "Phone")
        self.students_tree = ttk.Treeview(frame, columns=columns, show="headings")

        for col in columns:
            self.students_tree.heading(col, text=col, anchor="w")
            self.students_tree.column(col, anchor="w", width=130)

        vsb = ttk.Scrollbar(frame, orient="vertical", command=self.students_tree.yview)
        self.students_tree.configure(yscrollcommand=vsb.set)
        vsb.pack(side="right", fill="y")
        self.students_tree.pack(fill="both", expand=True, pady=5)

        self.students_tree.bind("<<TreeviewSelect>>", self.on_student_select)
        self.students_tree.bind("<Button-1>", self.on_treeview_click)

        # Alternate row colors
        self.students_tree.tag_configure('oddrow', background="#f9f9f9")
        self.students_tree.tag_configure('evenrow', background="#e6f0ff")

    # ---------------------- DATA HANDLING ----------------------
    def load_students(self, search=""):
        for item in self.students_tree.get_children():
            self.students_tree.delete(item)

        students = data_handler.get_all_students()
        search = search.lower()
        filtered = [s for s in students if search in s["name"].lower() or search in s["roll"].lower()] if search else students

        for i, s in enumerate(filtered):
            tag = 'evenrow' if i % 2 == 0 else 'oddrow'
            self.students_tree.insert("", "end", iid=s["id"], values=(s["roll"], s["name"], s["branch"], s["year"], s["phone"]), tags=(tag,))

        self.clear_form()

    def handle_submit(self):
        roll = self.roll_var.get().strip()
        name = self.name_var.get().strip()
        year = self.year_var.get()

        if not roll or not name or not year:
            messagebox.showerror("Validation Error", "Roll Number, Name, and Year are required.")
            return

        student_data = {
            "roll": roll,
            "name": name,
            "phone": self.phone_var.get(),
            "branch": self.branch_var.get(),
            "year": year,
            "dob": "", "email": "", "address": ""
        }

        if self.selected_student_id:
            result = data_handler.update_student(self.selected_student_id, student_data)
        else:
            result = data_handler.add_student(student_data)

        if result.startswith("Error"):
            messagebox.showerror("Error", result)
        else:
            messagebox.showinfo("Success", result)
            self.load_students()

    def delete_student_record(self):
        if not self.selected_student_id:
            messagebox.showerror("Error", "Select a student to delete.")
            return

        if messagebox.askyesno("Confirm Delete", f"Delete Roll No. {self.roll_var.get()}?"):
            result = data_handler.delete_student(self.selected_student_id)
            messagebox.showinfo("Result", result)
            self.load_students()

    def on_student_select(self, event):
        selected = self.students_tree.selection()
        if not selected:
            return

        student_id = selected[0]
        data = data_handler.get_student_by_id(student_id)
        if not data:
            return

        self.selected_student_id = student_id
        self.roll_var.set(data["roll"])
        self.name_var.set(data["name"])
        self.phone_var.set(data["phone"])
        self.branch_var.set(data["branch"])
        self.year_var.set(int(data["year"]))

        self.submit_btn.config(text="💾 Update Student")
        self.delete_btn.config(state=tk.NORMAL)

    def on_treeview_click(self, event):
        if not self.students_tree.identify_row(event.y):
            self.students_tree.selection_remove(self.students_tree.selection())
            self.clear_form()

    def clear_form(self):
        self.roll_var.set("")
        self.name_var.set("")
        self.phone_var.set("")
        self.branch_var.set("CS")
        self.year_var.set(1)
        self.selected_student_id = None
        self.submit_btn.config(text="➕ Add Student")
        self.delete_btn.config(state=tk.DISABLED)


if __name__ == "__main__":
    root = tk.Tk()
    app = StudentManagementApp(root)
    root.mainloop()
