import os
import tkinter as tk
from datetime import date
from tkinter import messagebox, ttk

from analysis import (
    DEFAAULTER_THRESHOLD,
    count_present_recursive,
    get_defaulters,
    get_unique_courses,
    run_analytics,
)
from model import InvalidRoll, Student
from storage import (
    append_record,
    build_students_from_records,
    generate_sample_data,
    load_records,
)

CSV_FILE = "attendance.csv"
INSIGHTS_FILE = "insights.txt"
BG_MAIN = "#F6F4F0"
BG_CARD = "#FFFFFF"
ACCENT = "#2F6F6D"
ACCENT_HOVER = "#245755"
TEXT_DARK = "#1F2933"
TEXT_MUTED = "#52606D"
DANGER = "#B83232"


class AttendanceUI:
    def __init__(self, root: tk.Tk):
        self.root = root
        self.root.title("Smart Attendance Tracker")
        self.root.geometry("880x630")
        self.root.configure(bg=BG_MAIN)

        self.records = load_records(CSV_FILE)
        self.students = build_students_from_records(self.records)

        self._build_layout()
        self.show_all_students()

    def _build_layout(self) -> None:
        header = tk.Frame(self.root, bg=BG_MAIN, pady=14, padx=22)
        header.pack(fill="x")

        tk.Label(
            header,
            text="Smart Attendance Tracker",
            font=("Segoe UI", 18, "bold"),
            bg=BG_MAIN,
            fg=TEXT_DARK,
        ).pack(anchor="w")

        tk.Label(
            header,
            text="Mark daily attendance, track 75% eligibility, and generate visual analytics",
            font=("Segoe UI", 10),
            bg=BG_MAIN,
            fg=TEXT_MUTED,
        ).pack(anchor="w")

        form_card = tk.Frame(
            self.root,
            bg=BG_CARD,
            padx=18,
            pady=14,
            highlightbackground="#E2DDD5",
            highlightthickness=1,
        )
        form_card.pack(fill="x", padx=22, pady=(0, 12))

        tk.Label(
            form_card,
            text="Mark New Attendance",
            font=("Segoe UI", 11, "bold"),
            bg=BG_CARD,
            fg=TEXT_DARK,
        ).grid(row=0, column=0, columnspan=6, sticky="w", pady=(0, 10))

        labels = ["Roll No (e.g. S101)", "Student Name", "Course Code", "Status", "Date (YYYY-MM-DD)"]
        for col, text in enumerate(labels):
            tk.Label(form_card, text=text, font=("Segoe UI", 9), bg=BG_CARD, fg=TEXT_MUTED).grid(
                row=1, column=col, sticky="w", padx=(0, 10)
            )

        self.roll_var = tk.StringVar()
        self.name_var = tk.StringVar()
        self.course_var = tk.StringVar(value="CS101")
        self.status_var = tk.StringVar(value="P")
        self.date_var = tk.StringVar(value=str(date.today()))

        tk.Entry(form_card, textvariable=self.roll_var, width=16, font=("Segoe UI", 10)).grid(
            row=2, column=0, padx=(0, 10), pady=(2, 4)
        )
        tk.Entry(form_card, textvariable=self.name_var, width=20, font=("Segoe UI", 10)).grid(
            row=2, column=1, padx=(0, 10), pady=(2, 4)
        )
        tk.Entry(form_card, textvariable=self.course_var, width=14, font=("Segoe UI", 10)).grid(
            row=2, column=2, padx=(0, 10), pady=(2, 4)
        )
        ttk.Combobox(
            form_card, textvariable=self.status_var, values=["P", "A"], width=8, state="readonly"
        ).grid(row=2, column=3, padx=(0, 10), pady=(2, 4))
        tk.Entry(form_card, textvariable=self.date_var, width=16, font=("Segoe UI", 10)).grid(
            row=2, column=4, padx=(0, 10), pady=(2, 4)
        )

        tk.Button(
            form_card,
            text="Save Entry",
            command=self.handle_mark_attendance,
            bg=ACCENT,
            fg="white",
            activebackground=ACCENT_HOVER,
            activeforeground="white",
            relief="flat",
            font=("Segoe UI", 10, "bold"),
            padx=14,
            pady=5,
            cursor="hand2",
        ).grid(row=2, column=5, padx=(6, 0))

        btn_bar = tk.Frame(self.root, bg=BG_MAIN)
        btn_bar.pack(fill="x", padx=22, pady=(0, 12))

        actions = [
            ("All Students", self.show_all_students),
            ("Defaulters (<75%)", self.show_defaulters),
            ("Run Analytics & Charts", self.handle_run_analytics),
            ("View Charts", self.open_charts_window),
            ("Reset Sample Data (90)", self.handle_reset_sample),
        ]
        for label, cmd in actions:
            tk.Button(
                btn_bar,
                text=label,
                command=cmd,
                bg=BG_CARD,
                fg=TEXT_DARK,
                relief="solid",
                bd=1,
                font=("Segoe UI", 9, "bold"),
                padx=12,
                pady=6,
                cursor="hand2",
            ).pack(side="left", padx=(0, 8))

        table_card = tk.Frame(
            self.root,
            bg=BG_CARD,
            padx=14,
            pady=12,
            highlightbackground="#E2DDD5",
            highlightthickness=1,
        )
        table_card.pack(fill="both", expand=True, padx=22, pady=(0, 16))

        self.section_title = tk.Label(
            table_card,
            text="Student Attendance Summary",
            font=("Segoe UI", 11, "bold"),
            bg=BG_CARD,
            fg=TEXT_DARK,
        )
        self.section_title.pack(anchor="w", pady=(0, 8))

        columns = ("roll_no", "name", "present", "overall_pct", "status", "courses")
        self.tree = ttk.Treeview(table_card, columns=columns, show="headings", height=12)

        headings = {
            "roll_no": ("Roll No", 90),
            "name": ("Student Name", 160),
            "present": ("Present / Total", 115),
            "overall_pct": ("Overall %", 95),
            "status": ("Eligibility", 115),
            "courses": ("Course Breakdown", 230),
        }
        for col, (title, width) in headings.items():
            self.tree.heading(col, text=title)
            self.tree.column(col, width=width, anchor="center" if col not in ("name", "courses") else "w")

        self.tree.tag_configure("defaulter", foreground=DANGER)
        self.tree.pack(fill="both", expand=True)

        self.status_label = tk.Label(
            self.root,
            text="Ready.",
            font=("Segoe UI", 9),
            bg=BG_MAIN,
            fg=TEXT_MUTED,
        )
        self.status_label.pack(anchor="w", padx=22, pady=(0, 10))

    def _clear_table(self) -> None:
        for item in self.tree.get_children():
            self.tree.delete(item)

    def handle_mark_attendance(self) -> None:
        try:
            roll_no = self.roll_var.get().strip().upper()
            name_input = self.name_var.get().strip()
            course_code = self.course_var.get().strip().upper()
            status = self.status_var.get().strip().upper()
            rec_date = self.date_var.get().strip() or str(date.today())

            if not course_code:
                raise ValueError("Please enter a course code.")

            existing = self.students.get(roll_no)
            if existing:
                name = existing.name
                existing.mark_attendance(course_code, status)
            else:
                new_student = Student(roll_no, name_input)
                new_student.mark_attendance(course_code, status)
                self.students[roll_no] = new_student
                name = new_student.name

            record = (rec_date, roll_no, name, course_code, status)
            append_record(record, CSV_FILE)
            self.records.append(record)

            self.roll_var.set("")
            self.name_var.set("")
            self.show_all_students()
            self.status_label.config(
                text=f"Saved ({len(self.students)} students): {rec_date} | {roll_no} ({name}) | {course_code} -> {status}"
            )

        except (InvalidRoll, ValueError) as err:
            messagebox.showerror("Validation Error", str(err))

    def show_all_students(self) -> None:
        self._clear_table()
        self.section_title.config(text="All Students Attendance Summary")
        student_list = sorted(
            self.students.values(), key=lambda s: s.get_overall_percentage(), reverse=True
        )
        courses = sorted(get_unique_courses(student_list))

        for st in student_list:
            combined = [item for statuses in st.attendance.values() for item in statuses]
            rec_present = count_present_recursive(combined)
            pct = st.get_overall_percentage()
            elig = "Defaulter (<75%)" if pct < DEFAAULTER_THRESHOLD else "Eligible"
            course_str = ", ".join(
                f"{c}: {st.get_course_percentage(c):.0f}%" for c in courses if c in st.attendance
            )
            tag = ("defaulter",) if pct < DEFAAULTER_THRESHOLD else ()
            self.tree.insert(
                "",
                "end",
                values=(st.roll_no, st.name, f"{rec_present}/{len(combined)}", f"{pct:.2f}%", elig, course_str),
                tags=tag,
            )
        self.status_label.config(text=f"Showing {len(student_list)} students.")

    def show_defaulters(self) -> None:
        self._clear_table()
        self.section_title.config(text=f"Defaulters List (Below {DEFAAULTER_THRESHOLD:.0f}%)")
        defaulters = get_defaulters(list(self.students.values()), DEFAAULTER_THRESHOLD)

        for st in defaulters:
            combined = [item for statuses in st.attendance.values() for item in statuses]
            rec_present = count_present_recursive(combined)
            pct = st.get_overall_percentage()
            self.tree.insert(
                "",
                "end",
                values=(st.roll_no, st.name, f"{rec_present}/{len(combined)}", f"{pct:.2f}%", "Defaulter", "-"),
                tags=("defaulter",),
            )
        self.status_label.config(text=f"Found {len(defaulters)} defaulter(s) below {DEFAAULTER_THRESHOLD:.0f}%.")

    def handle_run_analytics(self) -> None:
        try:
            summary = run_analytics(CSV_FILE, INSIGHTS_FILE, DEFAAULTER_THRESHOLD)
            msg = (
                f"Cleaned Rows: {summary['cleaned_rows']}\n"
                f"Mean Attendance: {summary['mean_pct']}%\n"
                f"Std Deviation: {summary['std_pct']}%\n"
                f"Defaulters (<75%): {summary['defaulters_count']}\n\n"
                f"Saved 3 charts and '{INSIGHTS_FILE}'."
            )
            self.status_label.config(text="Analytics & charts updated successfully.")
            messagebox.showinfo("Analytics Complete", msg)
        except FileNotFoundError:
            messagebox.showwarning("Missing Data", "attendance.csv not found. Add entries or click Reset Sample Data.")

    def open_charts_window(self) -> None:
        chart_files = [
            ("By Course", "course_attendance.png"),
            ("Daily Trend", "daily_trend.png"),
            ("Student Distribution", "attendance_distribution.png"),
        ]
        available = [(label, path) for label, path in chart_files if os.path.exists(path)]
        if not available:
            messagebox.showinfo("Charts Not Found", "Click 'Run Analytics & Charts' first to generate the chart images.")
            return

        win = tk.Toplevel(self.root)
        win.title("Attendance Analytics Charts")
        win.geometry("760x540")
        win.configure(bg=BG_MAIN)

        img_label = tk.Label(win, bg=BG_CARD)
        img_label.pack(fill="both", expand=True, padx=16, pady=12)

        def load_img(path: str) -> None:
            photo = tk.PhotoImage(file=path)
            img_label.config(image=photo)
            img_label.image = photo

        btn_row = tk.Frame(win, bg=BG_MAIN)
        btn_row.pack(pady=(0, 12))
        for label, path in available:
            tk.Button(
                btn_row,
                text=label,
                command=lambda p=path: load_img(p),
                bg=ACCENT,
                fg="white",
                relief="flat",
                font=("Segoe UI", 9, "bold"),
                padx=12,
                pady=5,
            ).pack(side="left", padx=6)

        load_img(available[0][1])

    def handle_reset_sample(self) -> None:
        count = generate_sample_data(CSV_FILE)
        self.records = load_records(CSV_FILE)
        self.students = build_students_from_records(self.records)
        self.show_all_students()
        self.status_label.config(text=f"Generated {count} fresh sample records in {CSV_FILE}.")


if __name__ == "__main__":
    app_root = tk.Tk()
    AttendanceUI(app_root)
    app_root.mainloop()