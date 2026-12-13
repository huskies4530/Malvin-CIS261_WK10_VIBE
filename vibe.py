# Malvin Tafirenyika
# CIS261
# WK10 VIBE Coding

from pathlib import Path
from typing import TypedDict


GRADE_FILE = Path("student_grades.txt")


class Student(TypedDict):
    name: str
    student_id: str
    scores: list[float]
    average: float
    grade: str


# AI-assisted development: AI helped draft and organize this program; the
# programmer remains responsible for reviewing and testing the final code.


def letter_grade(average: float) -> str:
    """Return the letter grade for a test-score average."""
    if average >= 90:
        return "A"
    if average >= 80:
        return "B"
    if average >= 70:
        return "C"
    if average >= 60:
        return "D"
    return "F"


def make_student(name: str, student_id: str, scores: list[float]) -> Student:
    """Create a student record and calculate its average and letter grade."""
    average = sum(scores) / len(scores)
    return {
        "name": name,
        "student_id": student_id,
        "scores": scores,
        "average": average,
        "grade": letter_grade(average),
    }


def get_nonempty_field(prompt: str) -> str:
    """Read a nonempty field that can safely be stored in the pipe format."""
    while True:
        value = input(prompt).strip()
        if not value:
            print("This field cannot be blank.")
        elif "|" in value:
            print("The pipe character (|) cannot be used in this field.")
        else:
            return value


def get_score(test_number: int) -> float:
    """Read one numeric score in the inclusive range 0 through 100."""
    while True:
        value = input(f"Enter test score {test_number} (0-100): ").strip()
        try:
            score = float(value)
        except ValueError:
            print("Enter a valid number.")
            continue

        if not 0 <= score <= 100:
            print("Score must be between 0 and 100.")
            continue
        return score


def add_student(students: list[Student]) -> None:
    """Collect and append one student record."""
    name = get_nonempty_field("Enter student name: ")
    student_id = get_nonempty_field("Enter student ID: ")
    scores = [get_score(number) for number in range(1, 4)]
    students.append(make_student(name, student_id, scores))
    print(f"Added {name} with a {students[-1]['grade']} average.")


def display_students(students: list[Student]) -> None:
    """Print student records in a readable table."""
    if not students:
        print("No student records to display.")
        return

    print(
        f"{'Name':<22} {'Student ID':<14} {'Test 1':>8} {'Test 2':>8} "
        f"{'Test 3':>8} {'Average':>9} {'Grade':>5}"
    )
    print("-" * 82)
    for student in students:
        score1, score2, score3 = student["scores"]
        print(
            f"{student['name']:<22} {student['student_id']:<14} "
            f"{score1:>8.2f} {score2:>8.2f} {score3:>8.2f} "
            f"{student['average']:>9.2f} {student['grade']:>5}"
        )


def search_students(students: list[Student]) -> None:
    """Find and display names containing a case-insensitive search term."""
    query = input("Enter all or part of the student name to search: ").strip()
    if not query:
        print("Enter a name to search for.")
        return

    matches = [
        student for student in students
        if query.casefold() in student["name"].casefold()
    ]
    if matches:
        display_students(matches)
    else:
        print("No matching students found.")


def display_statistics(students: list[Student]) -> None:
    """Show highest/lowest test scores, class average, and grade counts."""
    if not students:
        print("No student records are available for statistics.")
        return

    score_records = [
        (score, student["name"])
        for student in students
        for score in student["scores"]
    ]
    highest_score, highest_name = max(score_records)
    lowest_score, lowest_name = min(score_records)
    class_average = sum(score for score, _ in score_records) / len(score_records)

    print(f"Highest test score: {highest_score:.2f} ({highest_name})")
    print(f"Lowest test score:  {lowest_score:.2f} ({lowest_name})")
    print(f"Class average:      {class_average:.2f}")

    distribution = {grade: 0 for grade in "ABCDF"}
    for student in students:
        distribution[student["grade"]] += 1
    print("\nGrade distribution:")
    for grade, count in distribution.items():
        print(f"{grade}: {count}")


def save_records(students: list[Student]) -> bool:
    """Save records as name|ID|test1|test2|test3, reporting file errors."""
    try:
        with GRADE_FILE.open("w", encoding="utf-8") as grade_file:
            for student in students:
                fields = [
                    student["name"],
                    student["student_id"],
                    *(f"{score:.2f}" for score in student["scores"]),
                ]
                grade_file.write("|".join(fields) + "\n")
    except OSError as error:
        print(f"Could not save records to {GRADE_FILE}: {error}")
        return False

    print(f"Saved {len(students)} student record(s) to {GRADE_FILE}.")
    return True


def load_records() -> list[Student] | None:
    """Load valid records; return None if the file cannot be read."""
    try:
        with GRADE_FILE.open("r", encoding="utf-8") as grade_file:
            lines = grade_file.readlines()
    except FileNotFoundError:
        print(f"No saved records found at {GRADE_FILE}.")
        return None
    except (OSError, UnicodeError) as error:
        print(f"Could not load records from {GRADE_FILE}: {error}")
        return None

    students: list[Student] = []
    skipped = 0
    for line_number, line in enumerate(lines, start=1):
        fields = line.rstrip("\r\n").split("|")
        if len(fields) != 5 or not fields[0].strip() or not fields[1].strip():
            skipped += 1
            print(f"Skipping malformed record on line {line_number}.")
            continue

        try:
            scores = [float(value) for value in fields[2:]]
        except ValueError:
            skipped += 1
            print(f"Skipping invalid scores on line {line_number}.")
            continue
        if any(not 0 <= score <= 100 for score in scores):
            skipped += 1
            print(f"Skipping out-of-range scores on line {line_number}.")
            continue

        students.append(make_student(fields[0].strip(), fields[1].strip(), scores))

    print(f"Loaded {len(students)} student record(s) from {GRADE_FILE}.")
    if skipped:
        print(f"Skipped {skipped} invalid record(s).")
    return students


def display_menu() -> None:
    """Display the available actions."""
    print("\nStudent Grade Calculator")
    print("1. Add a student")
    print("2. Display all students")
    print("3. Search students by name")
    print("4. Class statistics and grade distribution")
    print("L. Load records from file")
    print("5. Save and exit")
    print("Press ESC to save and exit")


def main() -> None:
    """Run the calculator menu."""
    students: list[Student] = []
    loaded_students = load_records()
    if loaded_students is not None:
        students = loaded_students

    while True:
        display_menu()
        choice = input("Choose an option: ").strip().casefold()

        if choice == "1":
            add_student(students)
        elif choice == "2":
            display_students(students)
        elif choice == "3":
            search_students(students)
        elif choice == "4":
            display_statistics(students)
        elif choice == "l":
            loaded_students = load_records()
            if loaded_students is not None:
                students = loaded_students
        elif choice == "5" or choice == "\x1b":
            if save_records(students):
                print("Goodbye.")
                break
            print("Records were not saved; choose an option to continue.")
        else:
            print("Invalid option. Choose 1-5, L, or press ESC.")



if __name__ == "__main__":
    main()