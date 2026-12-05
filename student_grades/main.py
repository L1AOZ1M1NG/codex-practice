
import json
import math
import os
from pathlib import Path
import sys
from tempfile import NamedTemporaryFile


DEFAULT_DATA_PATH = Path(__file__).resolve().with_name("students.json")
DEFAULT_STUDENTS = (
    {"name": "Alice", "score": 85},
    {"name": "Bob", "score": 92},
    {"name": "Charlie", "score": 58},
    {"name": "David", "score": 76},
)
students = [student.copy() for student in DEFAULT_STUDENTS]


def _validate_students(records):
    if not isinstance(records, list):
        raise ValueError("学生名单必须是数组")
    for index, record in enumerate(records, start=1):
        if not isinstance(record, dict) or not isinstance(record.get("name"), str):
            raise ValueError(f"第 {index} 条记录必须包含字符串姓名")
        score = record.get("score")
        if type(score) is not int and (type(score) is not float or not math.isfinite(score)):
            raise ValueError(f"第 {index} 条记录必须包含有限数值成绩")


def load_students(path) -> list[dict]:
    try:
        with Path(path).open(encoding="utf-8") as source:
            records = json.load(source)
    except (ValueError, RecursionError) as error:
        raise ValueError(f"无法解析学生数据文件 {path}: {error}") from error
    _validate_students(records)
    return records


def save_students(path, records) -> None:
    _validate_students(records)
    try:
        payload = json.dumps(records, ensure_ascii=False, allow_nan=False, indent=2)
        encoded = (payload + "\n").encode("utf-8")
    except (TypeError, ValueError, RecursionError) as error:
        raise ValueError(f"无法编码学生记录: {error}") from error

    target = Path(path)
    temporary_path = None
    try:
        with NamedTemporaryFile(dir=target.parent, delete=False) as temporary_file:
            temporary_path = Path(temporary_file.name)
            temporary_file.write(encoded)
        os.replace(temporary_path, target)
        temporary_path = None
    finally:
        if temporary_path is not None:
            temporary_path.unlink(missing_ok=True)


def add_student(name, score, *, path=None) -> None:
    student = {"name": name, "score": score}
    if path is not None:
        save_students(path, [*students, student])
    students.append(student)


def find_student(name):
    """Return the first student with this exact name, or None."""
    return next((student for student in students if student["name"] == name), None)


def update_student_score(name, score, *, path=None) -> dict | None:
    """Update and return the first exact name match, or return None."""
    student = find_student(name)
    if student is not None:
        if path is not None:
            updated_student = {**student, "score": score}
            records = [updated_student if record is student else record for record in students]
            save_students(path, records)
        student["score"] = score
    return student


def delete_student(name, *, path=None) -> dict | None:
    """Remove and return the first student with this exact name, or None."""
    for index, student in enumerate(students):
        if student["name"] == name:
            if path is not None:
                save_students(path, students[:index] + students[index + 1:])
            return students.pop(index)
    return None


def get_average():
    total = sum(student["score"] for student in students)
    return total / len(students)


def get_top_student():
    return max(students, key=lambda student: student["score"])


def get_ranked_students():
    """Return students in descending score order, preserving ties."""
    return sorted(students, key=lambda student: student["score"], reverse=True)


def get_passed_students():
    return [
        student for student in students
        if student["score"] > 60
    ]


def show_students():
    for student in students:
        print(f'{student["name"]}: {student["score"]}')


def main(*, path=DEFAULT_DATA_PATH) -> None:
    try:
        records = load_students(path)
    except FileNotFoundError:
        records = [student.copy() for student in DEFAULT_STUDENTS]
        save_students(path, records)
    students[:] = records

    print("===== 学生成绩管理系统 =====")
    print("\n所有学生：")
    show_students()

    if students:
        print("\n平均成绩：", get_average())
        print("最高分学生：", get_top_student())
    print("及格学生：", get_passed_students())

    print("\n成绩排名：")
    for student in get_ranked_students():
        print(f'{student["name"]}: {student["score"]}')


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError) as error:
        print(f"学生数据处理失败: {error}", file=sys.stderr)
        raise SystemExit(1)
