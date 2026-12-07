import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from model import Student

DEFAAULTER_THRESHOLD = 75.0


def count_present_recursive(statuses: list[str], index: int = 0) -> int:
    """Recursively counts how many 'P' entries appear in a list of attendance statuses."""
    if index >= len(statuses):
        return 0
    current = 1 if statuses[index].strip().upper() == "P" else 0
    return current + count_present_recursive(statuses, index + 1)


def get_defaulters(students: list[Student], threshold: float = DEFAAULTER_THRESHOLD) -> list[Student]:
    """Uses a list comprehension and lambda sort key to return students below threshold."""
    low_attendance = [s for s in students if s.get_overall_percentage() < threshold]
    return sorted(low_attendance, key=lambda st: st.get_overall_percentage())


def get_unique_courses(students: list[Student]) -> set[str]:
    """Uses a set to collect all unique course codes across students."""
    return {course for s in students for course in s.attendance.keys()}


def run_analytics(
    csv_path: str = "attendance.csv",
    insights_path: str = "insights.txt",
    threshold: float = DEFAAULTER_THRESHOLD,
) -> dict:
    """Loads CSV with Pandas, cleans data, computes NumPy stats, plots 3 charts, and saves insights."""
    df = pd.read_csv(csv_path)

    # 1. Clean data: strip text, drop rows missing key fields, remove exact duplicates
    for col in ["date", "roll_no", "name", "course_code", "status"]:
        if col in df.columns:
            df[col] = df[col].astype(str).str.strip()

    df = df.dropna(subset=["date", "roll_no", "name", "course_code", "status"])
    df["course_code"] = df["course_code"].str.upper()
    df["status"] = df["status"].str.upper()
    df = df[df["status"].isin(["P", "A"])]
    df = df.drop_duplicates(subset=["date", "roll_no", "course_code"], keep="last")

    # Convert status to numeric indicator (1 = Present, 0 = Absent) for analysis & NumPy
    df["is_present"] = (df["status"] == "P").astype(int)

    # 2. Student-level attendance percentage
    student_summary = (
        df.groupby(["roll_no", "name"], as_index=False)["is_present"]
        .agg(present_classes="sum", total_classes="count")
    )
    student_summary["attendance_pct"] = np.round(
        (student_summary["present_classes"] / student_summary["total_classes"]) * 100, 2
    )
    student_summary = student_summary.sort_values(by="attendance_pct", ascending=True)

    # 3. Course-level attendance percentage
    course_summary = (
        df.groupby("course_code", as_index=False)["is_present"]
        .agg(present_classes="sum", total_classes="count")
    )
    course_summary["attendance_pct"] = np.round(
        (course_summary["present_classes"] / course_summary["total_classes"]) * 100, 2
    )

    # 4. Day-wise attendance trend
    daily_summary = (
        df.groupby("date", as_index=False)["is_present"]
        .agg(present_classes="sum", total_classes="count")
        .sort_values(by="date")
    )
    daily_summary["attendance_pct"] = np.round(
        (daily_summary["present_classes"] / daily_summary["total_classes"]) * 100, 2
    )

    # 5. NumPy statistics across student percentages
    pct_array = student_summary["attendance_pct"].to_numpy(dtype=float)
    mean_pct = float(np.mean(pct_array)) if len(pct_array) else 0.0
    std_pct = float(np.std(pct_array)) if len(pct_array) else 0.0
    min_pct = float(np.min(pct_array)) if len(pct_array) else 0.0
    max_pct = float(np.max(pct_array)) if len(pct_array) else 0.0

    defaulters_df = student_summary[student_summary["attendance_pct"] < threshold]

    # Chart 1: Bar chart of attendance % by course
    plt.figure(figsize=(7, 4))
    plt.bar(course_summary["course_code"], course_summary["attendance_pct"])
    plt.axhline(threshold, linestyle="--", label=f"Cutoff ({threshold:.0f}%)")
    plt.title("Attendance Percentage by Course")
    plt.xlabel("Course Code")
    plt.ylabel("Attendance (%)")
    plt.ylim(0, 105)
    plt.legend()
    plt.tight_layout()
    plt.savefig("course_attendance.png")
    plt.close()

    # Chart 2: Line chart of day-wise attendance trend
    plt.figure(figsize=(8, 4))
    plt.plot(daily_summary["date"], daily_summary["attendance_pct"], marker="o")
    plt.axhline(threshold, linestyle="--", label=f"Cutoff ({threshold:.0f}%)")
    plt.title("Day-Wise Attendance Trend")
    plt.xlabel("Date")
    plt.ylabel("Attendance (%)")
    plt.xticks(rotation=25)
    plt.ylim(0, 105)
    plt.legend()
    plt.tight_layout()
    plt.savefig("daily_trend.png")
    plt.close()

    # Chart 3: Bar/Histogram of student attendance percentages
    plt.figure(figsize=(7, 4))
    plt.bar(student_summary["roll_no"], student_summary["attendance_pct"])
    plt.axhline(threshold, linestyle="--", label=f"Cutoff ({threshold:.0f}%)")
    plt.title("Student Attendance Percentage")
    plt.xlabel("Roll Number")
    plt.ylabel("Attendance (%)")
    plt.ylim(0, 105)
    plt.legend()
    plt.tight_layout()
    plt.savefig("attendance_distribution.png")
    plt.close()

    # Write insights summary text file
    lines = [
        "SMART ATTENDANCE TRACKER - INSIGHTS SUMMARY",
        "=" * 46,
        f"Total valid records analyzed : {len(df)}",
        f"Total students             : {len(student_summary)}",
        f"Mean attendance (NumPy)    : {mean_pct:.2f}%",
        f"Std deviation (NumPy)      : {std_pct:.2f}%",
        f"Lowest / Highest           : {min_pct:.2f}% / {max_pct:.2f}%",
        f"Defaulters (< {threshold:.0f}%)       : {len(defaulters_df)}",
        "",
        "Course-wise Attendance:",
    ]
    for _, row in course_summary.iterrows():
        lines.append(f"  - {row['course_code']}: {row['attendance_pct']:.2f}%")

    lines.append("")
    lines.append(f"Defaulters (Below {threshold:.0f}%):")
    if defaulters_df.empty:
        lines.append("  - None")
    else:
        for _, row in defaulters_df.iterrows():
            lines.append(f"  - {row['roll_no']} ({row['name']}): {row['attendance_pct']:.2f}%")

    with open(insights_path, mode="w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")

    return {
        "cleaned_rows": len(df),
        "mean_pct": round(mean_pct, 2),
        "std_pct": round(std_pct, 2),
        "defaulters_count": len(defaulters_df),
        "insights_path": insights_path,
    }


if __name__ == "__main__":
    summary = run_analytics("attendance.csv", "insights.txt")
    print("Analytics complete:", summary)
    print("Recursion test ['P', 'A', 'P', 'P'] ->", count_present_recursive(["P", "A", "P", "P"]))