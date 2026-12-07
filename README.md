# Smart Attendance Tracker and Analytics System

A modular Python application for recording daily student attendance across courses, calculating course-wise and overall attendance percentages, flagging defaulters below the eligibility threshold, persisting records to CSV, and generating statistical summaries and visual charts.

## Features

- **Attendance Recording & Validation:** Add present (`P`) or absent (`A`) entries with automatic date defaulting (`YYYY-MM-DD`), roll number/name validation via a custom `InvalidRoll` exception, and duplicate student lookup.
- **Object-Oriented Domain Modeling:** Uses `Person` / `Student` and `Course` / `LabCourse` classes with encapsulation, inheritance, method overriding (polymorphism), and safe zero-division handling.
- **CSV Persistence & Sample Data:** Reads, appends, and generates sample attendance records in `attendance.csv`.
- **Analytics & Visualizations:** Uses recursion, list/dict comprehensions, Pandas, NumPy, and Matplotlib to compute summary metrics, write `insights.txt`, and generate charts (`course_attendance.png`, `daily_trend.png`, `attendance_distribution.png`).
- **Dual Interfaces:** Includes both a menu-driven command-line interface (`main.py`) and a Tkinter desktop graphical user interface (`gui.py`) backed by the same core modules.

## Project Structure

```text
.
├── model.py        # OOP classes (Person, Student, Course, LabCourse) and InvalidRoll exception
├── storage.py      # CSV file handling (load, append, build student objects, sample data)
├── analysis.py     # Recursion, defaulter filtering, and Pandas/NumPy/Matplotlib analytics
├── main.py         # Menu-driven Command-Line Interface (CLI)
├── gui.py          # Tkinter Graphical User Interface (GUI)
├── attendance.csv  # Persistent attendance records (generated/updated at runtime)
└── insights.txt    # Generated statistical summary report
