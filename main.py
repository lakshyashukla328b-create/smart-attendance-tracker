from datetime import date
from analysis import DEFAAULTER_THRESHOLD, count_present_recursive, get_defaulters, get_unique_courses, run_analytics
from model import Course, InvalidRoll, LabCourse, Student
from storage import append_record, build_students_from_records, generate_sample_data, load_records

CSV_FILE = "attendance.csv"
INSIGHTS_FILE = "insights.txt"


def display_menu() -> None:
    print("\n" + "=" * 45)
    print("       SMART ATTENDANCE TRACKER")
    print("=" * 45)
    print("1. Mark Attendance (Add New Entry)")
    print("2. View All Students & Attendance %")
    print("3. View Defaulters (< 75%)")
    print("4. Run Analytics, Charts & Insights")
    print("5. Regenerate Sample Data (90 Rows)")
    print("6. View Course Info (Inheritance Demo)")
    print("7. Exit")
    print("=" * 45)


def prompt_valid_choice() -> int:
    while True:
        raw = input("Enter choice (1-7): ").strip()
        try:
            choice = int(raw)
            if 1 <= choice <= 7:
                return choice
            print("Please enter a number between 1 and 7.")
        except ValueError:
            print("Invalid input. Please enter a whole number (1-7).")


def mark_new_attendance(students: dict[str, Student]) -> None:
    try:
        roll_no = input("Enter Roll Number (e.g., S101): ").strip().upper()
        # Validate roll number using Student's custom exception even if new
        existing = students.get(roll_no)
        if existing:
            name = existing.name
            print(f"Found student: {name} ({roll_no})")
        else:
            name = input("Enter Student Name: ").strip()
            student_check = Student(roll_no, name)
            name = student_check.name

        course_code = input("Enter Course Code (e.g., CS101): ").strip().upper()
        if not course_code:
            print("Course code cannot be empty.")
            return

        status = input("Enter Status (P for Present / A for Absent): ").strip().upper()
        if status not in ("P", "A"):
            print("Invalid status. Please enter 'P' or 'A'.")
            return

        record_date = input(f"Enter Date (YYYY-MM-DD) [default {date.today()}]: ").strip()
        if not record_date:
            record_date = str(date.today())

        if existing:
            existing.mark_attendance(course_code, status)
        else:
            new_student = Student(roll_no, name)
            new_student.mark_attendance(course_code, status)
            students[roll_no] = new_student

        append_record((record_date, roll_no, name, course_code, status), CSV_FILE)
        print(f"Saved: {record_date} | {roll_no} ({name}) | {course_code} -> {status}")

    except InvalidRoll as err:
        print(f"Roll Number Error: {err}")
    except ValueError as err:
        print(f"Input Error: {err}")


def show_students(students: dict[str, Student]) -> None:
    if not students:
        print("No student records found.")
        return

    student_list = list(students.values())
    sorted_students = sorted(student_list, key=lambda s: s.get_overall_percentage(), reverse=True)
    courses = sorted(get_unique_courses(student_list))

    print("\n--- Student Attendance Summary ---")
    for st in sorted_students:
        overall = st.get_overall_percentage()
        
        combined = [item for statuses in st.attendance.values() for item in statuses]
        rec_present = count_present_recursive(combined)
        course_parts = [
            f"{code}: {st.get_course_percentage(code):.1f}%"
            for code in courses
            if code in st.attendance
        ]
        courses_str = ", ".join(course_parts) if course_parts else "No courses"
        print(f"{st.summary()} | Present(rec): {rec_present}/{len(combined)} | {courses_str}")


def show_defaulters(students: dict[str, Student]) -> None:
    student_list = list(students.values())
    defaulters = get_defaulters(student_list, DEFAAULTER_THRESHOLD)

    print(f"\n--- Defaulters List (Below {DEFAAULTER_THRESHOLD:.0f}%) ---")
    if not defaulters:
        print("Great job! No students are below the threshold.")
        return

    for idx, st in enumerate(defaulters, start=1):
        print(f"{idx}. {st.roll_no} - {st.name}: {st.get_overall_percentage():.2f}%")


def show_courses_demo() -> None:
    sample_courses = [
        Course("CS101", "Programming Fundamentals"),
        LabCourse("CS102", "Python Programming Lab", "Lab-204"),
        Course("MA101", "Engineering Mathematics"),
    ]
    print("\n--- Course & LabCourse Polymorphism Demo ---")
    for course in sample_courses:
        print(" *", course.describe())


def main() -> None:
    records = load_records(CSV_FILE)
    students = build_students_from_records(records)

    while True:
        display_menu()
        choice = prompt_valid_choice()

        if choice == 1:
            mark_new_attendance(students)
        elif choice == 2:
            show_students(students)
        elif choice == 3:
            show_defaulters(students)
        elif choice == 4:
            try:
                result = run_analytics(CSV_FILE, INSIGHTS_FILE, DEFAAULTER_THRESHOLD)
                print("\n--- Analytics Completed ---")
                print(f"Cleaned rows     : {result['cleaned_rows']}")
                print(f"Mean attendance  : {result['mean_pct']}%")
                print(f"Std deviation    : {result['std_pct']}%")
                print(f"Defaulters count : {result['defaulters_count']}")
                print(f"Charts saved     : course_attendance.png, daily_trend.png, attendance_distribution.png")
                print(f"Report written   : {result['insights_path']}")
            except FileNotFoundError:
                print(f"'{CSV_FILE}' not found. Generate sample data first (Option 5) or mark attendance (Option 1).")
        elif choice == 5:
            count = generate_sample_data(CSV_FILE)
            records = load_records(CSV_FILE)
            students = build_students_from_records(records)
            print(f"Regenerated {count} sample records in '{CSV_FILE}'.")
        elif choice == 6:
            show_courses_demo()
        elif choice == 7:
            print("Exiting Smart Attendance Tracker. Good luck with your project and viva!")
            break


if __name__ == "__main__":
    main()