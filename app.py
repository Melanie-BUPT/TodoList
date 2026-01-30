import tkinter as tk
import pandas as pd
import os
import json
from datetime import date

class CalendarTodoApp:
    def __init__(self, root, data_file='./data.csv', config_file='./config.json'):
        self.root = root
        self.root.title("CalenDo")

        self.columns = []
        self.tasks = {}
        self.next_id = 0

        self.column_width = 200

        self.config_file = config_file
        self.data_file = data_file
        
        self.load_config()
        self.load_tasks()
        self.setup_ui()
        
        # Handle proper closing of application
        root.protocol("WM_DELETE_WINDOW", self.on_closing)
        
        # Start the app
        root.mainloop()
            
    def load_config(self):
        if os.path.exists(self.config_file):
            with open(self.config_file, 'r') as f:
                config = json.load(f)
                self.columns = config.get('columns')
                self.tasks = {col: [] for col in self.columns}
        else:
            self.columns = ["To Do", "In Progress", "Done"]
            
    def save_config(self):
        with open(self.config_file, 'w') as f:
            json.dump({'columns': self.columns}, f)

    def load_tasks(self):
        try:
            data = pd.read_csv(self.data_file)
            max_id = -1
            for i, row in data.iterrows():
                if row['Column'] not in self.columns:
                    self.columns.append(row['Column'])
                    self.tasks[row['Column']] = []
                
                task_id = int(row['ID']) if 'ID' in row and pd.notna(row['ID']) else i
                max_id = max(max_id, task_id)
                
                task_date = row['Date'] if 'Date' in row and pd.notna(row['Date']) else str(date.today())
                completed = bool(row['Completed']) if 'Completed' in row and pd.notna(row['Completed']) else False

                self.tasks[row['Column']].append({
                    'id': task_id,
                    'desc': row['Description'],
                    'date': task_date,
                    'completed': completed
                })
            self.next_id = max_id + 1
        except (FileNotFoundError, pd.errors.EmptyDataError):
            # No task file exists, so don't load in any tasks
            self.next_id = 0
        
    def save_tasks(self):
        data = []
        for col in self.columns:
            for task in self.tasks[col]:
                data.append({
                    'ID': task['id'], 
                    'Column': col, 
                    'Description': task['desc'],
                    'Date': task['date'],
                    'Completed': task['completed']
                })
        pd.DataFrame(data).to_csv(self.data_file, index=False)

    def setup_ui(self):
        # Clear any existing UI elements and rebuild
        for widget in self.root.winfo_children():
            widget.destroy()
            
        # Create column management buttons
        control_frame = tk.Frame(self.root)
        control_frame.grid(row=0, column=0, columnspan=len(self.columns), sticky="ew", padx=10, pady=5)
        
        add_col_btn = tk.Button(control_frame, text="Add Column", command=self.add_column)
        add_col_btn.pack(side="left", padx=5)

        for idx, col in enumerate(self.columns):
            frame = tk.LabelFrame(self.root, text=col, padx=10, pady=10, width=self.column_width, height=600)
            frame.grid(row=1, column=idx, padx=10, sticky="nsew")
            frame.grid_propagate(False)
            
            # Column header frame with rename and delete buttons
            header_frame = tk.Frame(frame)
            header_frame.pack(fill='x', pady=(0, 10))
            
            # Create rename button
            rename_btn = tk.Button(header_frame, text="Rename", command=lambda c=col: self.rename_column(c))
            rename_btn.pack(side="right", padx=2)
            
            # Create delete button
            delete_btn = tk.Button(header_frame, text="X", command=lambda c=col: self.delete_column(c))
            delete_btn.pack(side="right", padx=2)
            
            # Add tasks from loaded data
            for task in self.tasks[col]:
                task_frame = tk.Frame(frame, bg="white", bd=1, relief="raised")
                task_frame.pack(pady=2, fill="x")
                
                var = tk.BooleanVar(value=task['completed'])
                cb = tk.Checkbutton(task_frame, variable=var, bg="white", 
                                    command=lambda t=task, v=var: self.toggle_task(t, v))
                cb.pack(side="left")
                
                label_text = f"[{task['date']}] {task['desc']}"
                lbl = tk.Label(task_frame, text=label_text, bg="white", anchor="w")
                lbl.pack(side="left", fill="x", expand=True)
                
            # Add a placeholder if no tasks exist
            if not self.tasks[col]:
                task = tk.Label(frame, text="No tasks!", bd=1, padx=5, pady=5, width=20)
                task.pack(pady=2, fill="x")
    
            input_frame = tk.Frame(self.root)
            input_frame.grid(row=2, column=idx, padx=10, sticky="n")
    
            entry = tk.Entry(input_frame, width=15)
            entry.pack(side="left")
            entry.bind("<Return>", lambda e, c=col, ent=entry: self.add_task(c, ent.get(), ent))
    
            button = tk.Button(input_frame, text="Add", command=lambda c=col, ent=entry: self.add_task(c, ent.get(), ent))
            button.pack(side="left", padx=2, pady=10)

    def add_task(self, column, task_text, entry_widget=None):
        if not task_text.strip():
            return
        
        # Clear the input box
        if entry_widget:
            entry_widget.delete(0, tk.END)

        self.tasks[column].append({
            'id': self.next_id,
            'desc': task_text,
            'date': str(date.today()),
            'completed': False
        })
        self.next_id += 1
        self.setup_ui()

    def toggle_task(self, task, var):
        task['completed'] = var.get()
            
    def add_column(self):
        dialog = tk.Toplevel(self.root)
        dialog.title("Add Column")
        
        tk.Label(dialog, text="Column Name:").pack(pady=5)
        entry = tk.Entry(dialog, width=20)
        entry.pack(pady=5)
        
        def confirm():
            name = entry.get().strip()
            if name and name not in self.columns:
                self.columns.append(name)
                self.tasks[name] = []
                self.save_config()
                self.setup_ui()
            dialog.destroy()
        
        tk.Button(dialog, text="Add", command=confirm).pack(pady=10)
        
        # Center the dialog
        dialog.geometry("250x150")
        dialog.transient(self.root)
        dialog.grab_set()
        self.root.wait_window(dialog)

    def rename_column(self, column):
        dialog = tk.Toplevel(self.root)
        dialog.title("Rename Column")
        
        tk.Label(dialog, text="New Name:").pack(pady=5)
        entry = tk.Entry(dialog, width=20)
        entry.insert(0, column)
        entry.pack(pady=5)
        
        def confirm():
            new_name = entry.get().strip()
            if new_name and new_name not in self.columns:
                idx = self.columns.index(column)
                self.columns[idx] = new_name
                self.tasks[new_name] = self.tasks.pop(column)
                self.save_config()
                self.setup_ui()
            dialog.destroy()
        
        tk.Button(dialog, text="Rename", command=confirm).pack(pady=10)
        
        # Center the dialog
        dialog.geometry("250x150")
        dialog.transient(self.root)
        dialog.grab_set()
        self.root.wait_window(dialog)

    def delete_column(self, column):
        if len(self.columns) <= 1:
            return  # Don't allow deleting the last column
            
        dialog = tk.Toplevel(self.root)
        dialog.title("Confirm Delete")
        
        tk.Label(dialog, text=f"Delete column '{column}'?").pack(pady=10)
        tk.Label(dialog, text="All tasks in this column will be lost.").pack(pady=5)
        
        button_frame = tk.Frame(dialog)
        button_frame.pack(pady=10)
        
        def confirm():
            self.columns.remove(column)
            del self.tasks[column]
            self.save_config()
            self.setup_ui()
            dialog.destroy()
        
        tk.Button(button_frame, text="Cancel", command=dialog.destroy).pack(side="left", padx=10)
        tk.Button(button_frame, text="Delete", command=confirm).pack(side="left", padx=10)
        
        # Center the dialog
        dialog.geometry("300x150")
        dialog.transient(self.root)
        dialog.grab_set()
        self.root.wait_window(dialog)

    def on_closing(self):
        self.save_config()
        self.save_tasks()
        self.root.destroy()

if __name__ == "__main__":
    root = tk.Tk()
    app = CalendarTodoApp(root)
