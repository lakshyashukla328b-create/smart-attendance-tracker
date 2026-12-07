class InvalidRoll(Exception):
    pass


class Person:
    def __init__(self, name: str):
        cleaned_name = name.strip()
        if not cleaned_name:
            raise ValueError("Name cannot be empty.")
        self._name = cleaned_name

    @property
    def name(self) -> str:
        return self._name

    def summary(self) -> str:
        return f"Name: {self._name}"


class Course:
    def __init__(self, course_code: str, course_name: str):
        code = course_code.strip().upper()
        title = course_name.strip()
        if not code or not title:
            raise ValueError("Course code and course name are required.")
        self._course_code = code
        self._course_name = title

    @property
    def course_code(self) -> str:
        return self._course_code

    @property
    def course_name(self) -> str:
        return self._course_name

    def describe(self) -> str:
        return f"{self._course_code} - {self._course_name}"


class LabCourse(Course):
    def __init__(self, course_code: str, course_name: str, lab_room: str):
        super().__init__(course_code, course_name)
        self._lab_room = lab_room.strip() or "Lab-1"

    def describe(self) -> str:
        return f"{self._course_code} - {self._course_name} [Lab: {self._lab_room}]"


class Student(Person):
    def __init__(self, roll_no: str, name: str):
        super().__init__(name)
        self._roll_no = self._validate_roll_no(roll_no)
        self._attendance: dict[str, list[str]] = {}

    @staticmethod
    def _validate_roll_no(roll_no: str) -> str:
        cleaned = str(roll_no).strip().upper()
        if not cleaned or not cleaned.isalnum() or not (3 <= len(cleaned) <= 12):
            raise InvalidRoll(f"Invalid roll number '{roll_no}'. Use 3-12 letters/digits.")
        return cleaned

    @property
    def roll_no(self) -> str:
        return self._roll_no

    @property
    def attendance(self) -> dict[str, list[str]]:
        return self._attendance

    def mark_attendance(self, course_code: str, status: str) -> None:
        code = course_code.strip().upper()
        norm_status = status.strip().upper()
        if norm_status not in ("P", "A"):
            raise ValueError("Status must be 'P' (Present) or 'A' (Absent).")
        self._attendance.setdefault(code, []).append(norm_status)

    def get_course_percentage(self, course_code: str) -> float:
        code = course_code.strip().upper()
        records = self._attendance.get(code, [])
        if not records:
            return 0.0
        present_count = sum(1 for s in records if s == "P")
        return round((present_count / len(records)) * 100, 2)

    def get_overall_percentage(self) -> float:
        all_records = [status for statuses in self._attendance.values() for status in statuses]
        if not all_records:
            return 0.0
        present_count = sum(1 for s in all_records if s == "P")
        return round((present_count / len(all_records)) * 100, 2)

    def summary(self) -> str:
        return f"Roll No: {self._roll_no} | {super().summary()} | Overall: {self.get_overall_percentage()}%"


if __name__ == "__main__":
    print("Starting model.py test...")
    c = Course("CS101", "Python Programming")
    s = Student("S101", "Riya")
    s.mark_attendance("CS101", "P")
    s.mark_attendance("CS101", "A")
    print(c.describe())
    print(s.summary())
    print("CS101 %:", s.get_course_percentage("CS101"))