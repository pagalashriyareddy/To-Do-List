import tkinter as tk
from tkinter import messagebox, simpledialog
from tkinter import ttk
import json
import os
from datetime import datetime

FILE_NAME = "advanced_tasks.json"

# Load saved tasks
def load_tasks():
    if os.path.exists(FILE_NAME):
        with open(FILE_NAME, "r") as file:
            return json.load(file)
    return []

# Save tasks
def save_tasks():
    with open(FILE_NAME, "w") as file:
        json.dump(tasks, file, indent=4)

# Update treeview based on filter/search
def update_listbox():
    search_query = search_var.get().lower()
    filter_choice = filter_var.get()
    tree.delete(*tree.get_children())

    for real_index, task in enumerate(tasks):
        title = task["title"]
        done = task["done"]
        created = task["created"]
        # apply search filter
        if search_query and search_query not in title.lower():
            continue
        # apply status filter
        if filter_choice == "Pending" and done:
            continue
        if filter_choice == "Completed" and not done:
            continue
        # insert: values[0] is REAL index in tasks (so commands can use it safely)
        display_title = f"{real_index+1}. {title}"
        tree.insert("", "end", values=(real_index, display_title, "✔️" if done else "❌", created))

# Add new task
def add_task():
    title = task_entry.get().strip()
    if title:
        tasks.append({
            "title": title,
            "done": False,
            "created": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        })
        save_tasks()
        update_listbox()
        task_entry.delete(0, tk.END)
    else:
        messagebox.showwarning("Warning", "Please enter a task!")

# Mark selected task as done
def mark_done():
    selected = tree.selection()
    if not selected:
        messagebox.showwarning("Warning", "Select a task to mark as done!")
        return
    real_index = int(tree.item(selected[0])["values"][0])
    tasks[real_index]["done"] = True
    save_tasks()
    update_listbox()

# Delete task
def delete_task():
    selected = tree.selection()
    if not selected:
        messagebox.showwarning("Warning", "Select a task to delete!")
        return
    real_index = int(tree.item(selected[0])["values"][0])
    if messagebox.askyesno("Confirm", f"Delete task: {tasks[real_index]['title']} ?"):
        del tasks[real_index]
        save_tasks()
        update_listbox()

# Edit selected task
def edit_task():
    selected = tree.selection()
    if not selected:
        messagebox.showwarning("Warning", "Select a task to edit!")
        return
    real_index = int(tree.item(selected[0])["values"][0])
    old_title = tasks[real_index]["title"]

    new_title = simpledialog.askstring("Edit Task", "Edit task name:", initialvalue=old_title)
    if new_title and new_title.strip():
        tasks[real_index]["title"] = new_title.strip()
        save_tasks()
        update_listbox()

# Clear all tasks
def clear_all():
    if messagebox.askyesno("Confirm", "Are you sure you want to clear all tasks?"):
        tasks.clear()
        save_tasks()
        update_listbox()

# ---------------- UI ----------------
root = tk.Tk()
root.title("📝 TO DO LIST")
root.geometry("720x550")
root.config(bg="#e8f0fe")

tk.Label(root, text="📝 TO DO LIST", font=("Arial", 22, "bold"), bg="#e8f0fe", fg="#1a73e8").pack(pady=10)

frame = tk.Frame(root, bg="#e8f0fe")
frame.pack(pady=10)

task_entry = tk.Entry(frame, font=("Arial", 14), width=40, bd=2, relief="solid")
task_entry.grid(row=0, column=0, padx=5)
tk.Button(frame, text="Add Task", font=("Arial", 12, "bold"), bg="#4caf50", fg="white", command=add_task).grid(row=0, column=1, padx=5)

search_frame = tk.Frame(root, bg="#e8f0fe")
search_frame.pack(pady=5)

search_var = tk.StringVar()
filter_var = tk.StringVar(value="All")

tk.Label(search_frame, text="🔍 Search:", bg="#e8f0fe", font=("Arial", 12)).grid(row=0, column=0, padx=5)
tk.Entry(search_frame, textvariable=search_var, font=("Arial", 12), width=25).grid(row=0, column=1, padx=5)
search_var.trace("w", lambda *args: update_listbox())

tk.Label(search_frame, text="Filter:", bg="#e8f0fe", font=("Arial", 12)).grid(row=0, column=2, padx=5)
filter_menu = ttk.Combobox(search_frame, textvariable=filter_var, values=["All", "Pending", "Completed"], width=12, state="readonly")
filter_menu.grid(row=0, column=3, padx=5)
filter_menu.bind("<<ComboboxSelected>>", lambda e: update_listbox())

# Treeview: first column stores REAL index (hidden width small)
columns = ("idx", "Task", "Status", "Created")
tree = ttk.Treeview(root, columns=columns, show="headings", height=15)
tree.heading("idx", text="#")
tree.heading("Task", text="Task")
tree.heading("Status", text="Status")
tree.heading("Created", text="Created")

tree.column("idx", width=40, anchor="center")   # real index
tree.column("Task", width=350, anchor="w")
tree.column("Status", width=80, anchor="center")
tree.column("Created", width=180, anchor="center")
tree.pack(pady=10)

scrollbar = ttk.Scrollbar(root, orient="vertical", command=tree.yview)
tree.configure(yscrollcommand=scrollbar.set)
scrollbar.place(x=700, y=190, height=320)

button_frame = tk.Frame(root, bg="#e8f0fe")
button_frame.pack(pady=10)

buttons = [
    ("Mark Done", "#2196f3", mark_done),
    ("Edit Task", "#ff9800", edit_task),
    ("Delete Task", "#f44336", delete_task),
    ("Clear All", "#9e9e9e", clear_all),
]
for i, (text, color, cmd) in enumerate(buttons):
    tk.Button(button_frame, text=text, font=("Arial", 12, "bold"), bg=color, fg="white", width=12, command=cmd).grid(row=0, column=i, padx=5)

tk.Label(root, text="© 2025| TO DO LIST", font=("Arial", 10), bg="#e8f0fe", fg="#555").pack(side=tk.BOTTOM, pady=10)

# Load tasks and run
tasks = load_tasks()
update_listbox()

root.mainloop()
