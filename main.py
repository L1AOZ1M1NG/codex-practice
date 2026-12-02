
students = [
    {"name": "Alice", "score": 85},
    {"name": "Bob", "score": 92},
    {"name": "Charlie", "score": 58},
    {"name": "David", "score": 76},
]


def add_student(name, score):
    students.append({"name": name, "score": score})


def find_student(name):
    """Return the first student with this exact name, or None."""
    return next((student for student in students if student["name"] == name), None)


def get_average():
    total = sum(student["score"] for student in students)
    return total / len(students)


def get_top_student():
    return min(students, key=lambda student: student["score"])


def get_passed_students():
    return [
        student for student in students
        if student["score"] > 60
    ]


def show_students():
    for student in students:
        print(f'{student["name"]}: {student["score"]}')


def main():
    print("===== 学生成绩管理系统 =====")

    add_student("Emma", 88)

    print("\n所有学生：")
    show_students()

    print("\n平均成绩：", get_average())
    print("最高分学生：", get_top_student())
    print("及格学生：", get_passed_students())
    print("按姓名查找 Emma：", find_student("Emma"))


if __name__ == "__main__":
    main()
