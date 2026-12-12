#Jason Tellez
#CIS261
#WK10 VIBE Coding

import os
import sys


DATA_FILE = "student_grades.txt"


class Student:
    def __init__(self, name: str, student_id: str, test_scores: list[float]) -> None:
        self.name = name
        self.id = student_id
        self.test_scores = test_scores
        self.average = sum(test_scores) / len(test_scores)
        self.grade = self.calculate_grade()

    def calculate_grade(self) -> str:
        if self.average >= 90:
            return "A"
        if self.average >= 80:
            return "B"
        if self.average >= 70:
            return "C"
        if self.average >= 60:
            return "D"
        return "F"


def prompt_for_text(prompt: str) -> str:
    while True:
        value = input(prompt).strip()
        if not value:
            print("This field cannot be blank.")
        elif "|" in value:
            print("The | character is not allowed.")
        else:
            return value


def prompt_for_score(test_number: int) -> float:
    while True:
        try:
            score = float(input(f"Enter Test {test_number} score (0-100): "))
        except ValueError:
            print("Please enter a numeric score.")
            continue

        if 0 <= score <= 100:
            return score
        print("Score must be between 0 and 100.")


def add_student(students: list[Student]) -> None:
    print("\nAdd a student")
    name = prompt_for_text("Student name: ")
    student_id = prompt_for_text("Student ID: ")
    scores = [prompt_for_score(number) for number in range(1, 4)]
    student = Student(name, student_id, scores)
    students.append(student)
    print(
        f"Added {student.name}. Average: {student.average:.2f}, "
        f"Grade: {student.grade}"
    )


def display_students(students: list[Student]) -> None:
    if not students:
        print("\nNo student records to display.")
        return

    headers = ("Name", "ID", "Test 1", "Test 2", "Test 3", "Average", "Grade")
    rows = [
        (
            student.name,
            student.id,
            *(f"{score:.2f}" for score in student.test_scores),
            f"{student.average:.2f}",
            student.grade,
        )
        for student in students
    ]
    widths = [
        max(len(headers[index]), *(len(row[index]) for row in rows))
        for index in range(len(headers))
    ]
    separator = "-+-".join("-" * width for width in widths)

    print()
    print(" | ".join(value.ljust(widths[index]) for index, value in enumerate(headers)))
    print(separator)
    for row in rows:
        print(" | ".join(value.ljust(widths[index]) for index, value in enumerate(row)))


def display_class_statistics(students: list[Student]) -> None:
    if not students:
        print("\nNo student records available for statistics.")
        return

    highest = max(students, key=lambda student: student.average)
    lowest = min(students, key=lambda student: student.average)
    class_average = sum(student.average for student in students) / len(students)
    print("\nClass Statistics")
    print(f"Highest average: {highest.average:.2f} ({highest.name})")
    print(f"Lowest average:  {lowest.average:.2f} ({lowest.name})")
    print(f"Class average:   {class_average:.2f}")


def search_student(students: list[Student]) -> None:
    if not students:
        print("\nNo student records available to search.")
        return

    name = input("\nEnter the student name to search for: ").strip()
    matches = [
        student for student in students if student.name.casefold() == name.casefold()
    ]
    if matches:
        display_students(matches)
    else:
        print(f"No student found with the name '{name}'.")


def save_students(students: list[Student], filename: str = DATA_FILE) -> bool:
    try:
        with open(filename, "w", encoding="utf-8") as file:
            for student in students:
                scores = "|".join(f"{score:.2f}" for score in student.test_scores)
                file.write(
                    f"{student.name}|{student.id}|{scores}|"
                    f"{student.average:.2f}|{student.grade}\n"
                )
    except OSError as error:
        print(f"Error saving student records: {error}")
        return False

    return True


def load_students(filename: str = DATA_FILE) -> list[Student]:
    students = []
    try:
        with open(filename, "r", encoding="utf-8") as file:
            for line_number, line in enumerate(file, start=1):
                fields = line.rstrip("\n").split("|")
                if len(fields) != 7:
                    print(f"Skipping invalid record on line {line_number}.")
                    continue
                try:
                    scores = [float(value) for value in fields[2:5]]
                    if any(not 0 <= score <= 100 for score in scores):
                        raise ValueError("score outside the allowed range")
                    float(fields[5])
                    student = Student(fields[0], fields[1], scores)
                    if not fields[0] or not fields[1]:
                        raise ValueError("name or ID is blank")
                except ValueError:
                    print(f"Skipping invalid record on line {line_number}.")
                    continue
                students.append(student)
    except FileNotFoundError:
        print("No saved student file found. Starting with an empty student list.")
    except (OSError, UnicodeError) as error:
        print(f"Error loading student records: {error}")

    return students


def read_menu_choice() -> str:
    prompt = "\nSelect 1-5, or press ESC to exit: "
    if not sys.stdin.isatty():
        return input(prompt).strip().casefold()

    print(prompt, end="", flush=True)
    if os.name == "nt":
        import msvcrt

        choice = msvcrt.getwch()
    else:
        import termios
        import tty

        file_descriptor = sys.stdin.fileno()
        previous_settings = termios.tcgetattr(file_descriptor)
        try:
            tty.setraw(file_descriptor)
            choice = sys.stdin.read(1)
        finally:
            termios.tcsetattr(file_descriptor, termios.TCSADRAIN, previous_settings)
    print()
    return choice.casefold()


def main() -> None:
    students = load_students()
    print("Student Grade Calculator")

    while True:
        print("\n1. Add a student")
        print("2. Display all students")
        print("3. Search for a student by name")
        print("4. Display class statistics")
        print("5. Save and exit")
        choice = read_menu_choice()

        if choice in ("\x1b", "esc", "escape", "5"):
            if save_students(students):
                print("Student records saved. Goodbye!")
                return
            print("Records were not saved. Choose an option or try exiting again.")
        elif choice == "1":
            add_student(students)
        elif choice == "2":
            display_students(students)
        elif choice == "3":
            search_student(students)
        elif choice == "4":
            display_class_statistics(students)
        else:
            print("Invalid choice. Select 1-5 or press ESC to exit.")


if __name__ == "__main__":
    main()
