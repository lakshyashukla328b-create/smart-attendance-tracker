import csv
import os
import random
from model import Student

CSV_HEADERS = ["date", "roll_no", "name", "course_code", "status"]
def save_records(records: list[tuple[str, str, str, str, str]], filename: str = "attendance.csv") -> None:
    with open(filename, mode="w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(CSV_HEADERS)
        writer.writerows(records)
def append_record(record: tuple[str, str, str, str, str], filename: str = "attendance.csv") -> None:
    file_exists = os.path.exists(filename)
    with open(filename, mode="a", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        if not file_exists or os.path.getsize(filename) == 0:
            writer.writerow(CSV_HEADERS)
        writer.writerow(record)
def load_records(filename: str = "attendance.csv") -> list[tuple[str, str, str, str, str]]:
    if not os.path.exists(filename):
        return []
    records = []
    with open(filename, mode="r", newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            records.append((
                row.get("date", "").strip(),
                row.get("roll_no", "").strip().upper(),
                row.get("name", "").strip(),
                row.get("course_code", "").strip().upper(),
                row.get("status", "").strip().upper(),
            ))
    return records
def build_students_from_records(
    records: list[tuple[str, str, str, str, str]]
) -> dict[str, Student]:
    students: dict[str, Student] = {}
    for _, roll_no, name, course_code, status in records:
        if not roll_no or not name or not course_code or status not in ("P", "A"):
            continue
        if roll_no not in students:
            students[roll_no] = Student(roll_no, name)
        students[roll_no].mark_attendance(course_code, status)
    return students
def generate_sample_data(filename: str = "attendance.csv") -> int:
    sample_students = [
        ("S101", "Lakshya Shukla"),
        ("S102", "Prachi"),
        ("S103", "Aditya Chauhan"),
        ("S104", "Yash Sharma"),
        ("S105", "Kaushik Shankar"),
        ("S106", "Harsh Veer"),
    ]
    courses = ["CS101", "MA101", "EC101"]
    dates = ["2026-10-01", "2026-10-02", "2026-10-03", "2026-10-04", "2026-10-05"]
    present_weights = {
        "S101": 0.90,
        "S102": 0.85,
        "S103": 0.60,  
        "S104": 0.95,
        "S105": 0.55,  
        "S106": 0.80,
    }
    random.seed(42)
    records = []
    for date in dates:
        for course_code in courses:
            for roll_no, name in sample_students:
                status = "P" if random.random() < present_weights[roll_no] else "A"
                records.append((date, roll_no, name, course_code, status))
    save_records(records, filename)
    return len(records)
if __name__ == "__main__":
    count = generate_sample_data("attendance.csv")
    print(f"Generated {count} sample rows in attendance.csv")
    loaded = load_records("attendance.csv")
    students = build_students_from_records(loaded)
    for s in students.values():
        print(s.summary())