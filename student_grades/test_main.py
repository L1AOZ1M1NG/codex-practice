from pathlib import Path
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch

if __package__:
    from . import main
else:
    import main


class TopStudentTests(unittest.TestCase):
    def test_returns_student_with_highest_score(self):
        students = [
            {"name": "Alice", "score": 85},
            {"name": "Bob", "score": 92},
            {"name": "Charlie", "score": 58},
        ]
        with patch.object(main, "students", students):
            self.assertEqual(main.get_top_student(), {"name": "Bob", "score": 92})


class FindStudentTests(unittest.TestCase):
    def setUp(self):
        students = patch.object(main, "students", [])
        students.start()
        self.addCleanup(students.stop)
        main.add_student("Emma", 88)

    def test_returns_matching_student(self):
        self.assertEqual(main.find_student("Emma"), {"name": "Emma", "score": 88})

    def test_returns_none_for_unknown_name(self):
        self.assertIsNone(main.find_student("Frank"))

    def test_returns_first_student_with_duplicate_name(self):
        main.add_student("Emma", 95)
        self.assertEqual(main.find_student("Emma"), {"name": "Emma", "score": 88})


class UpdateStudentScoreTests(unittest.TestCase):
    def test_updates_only_first_student_with_duplicate_name(self):
        students = [{"name": "Emma", "score": 88}, {"name": "Emma", "score": 95}]
        with patch.object(main, "students", students):
            self.assertEqual(main.update_student_score("Emma", 90),
                             {"name": "Emma", "score": 90})
        self.assertEqual(students, [
            {"name": "Emma", "score": 90},
            {"name": "Emma", "score": 95},
        ])

    def test_returns_none_when_no_name_matches_exactly(self):
        students = [{"name": "Emma", "score": 88}]
        with patch.object(main, "students", students):
            self.assertIsNone(main.update_student_score("emma", 90))
        self.assertEqual(students, [{"name": "Emma", "score": 88}])


class DeleteStudentTests(unittest.TestCase):
    def setUp(self):
        students = patch.object(main, "students", [])
        students.start()
        self.addCleanup(students.stop)
        main.add_student("Emma", 88)
        main.add_student("Bob", 92)

    def test_removes_and_returns_matching_student(self):
        self.assertEqual(main.delete_student("Emma"), {"name": "Emma", "score": 88})
        self.assertEqual(main.students, [{"name": "Bob", "score": 92}])

    def test_returns_none_when_no_name_matches_exactly(self):
        original_students = main.students.copy()
        self.assertIsNone(main.delete_student("emma"))
        self.assertEqual(main.students, original_students)

    def test_removes_only_first_student_with_duplicate_name(self):
        main.add_student("Emma", 95)
        self.assertEqual(main.delete_student("Emma"), {"name": "Emma", "score": 88})
        self.assertEqual(main.students, [
            {"name": "Bob", "score": 92},
            {"name": "Emma", "score": 95},
        ])


class RankedStudentsTests(unittest.TestCase):
    def test_sorts_by_descending_score_and_keeps_ties_in_original_order(self):
        students = [
            {"name": "Alice", "score": 85},
            {"name": "Bob", "score": 92},
            {"name": "Charlie", "score": 92},
            {"name": "David", "score": 58},
        ]
        original_order = students.copy()
        with patch.object(main, "students", students):
            ranked = main.get_ranked_students()

        self.assertEqual([student["name"] for student in ranked],
                         ["Bob", "Charlie", "Alice", "David"])
        self.assertEqual(students, original_order)

    def test_returns_empty_list_when_there_are_no_students(self):
        with patch.object(main, "students", []):
            self.assertEqual(main.get_ranked_students(), [])


class PersistenceTests(unittest.TestCase):
    def setUp(self):
        directory = TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.path = Path(directory.name) / "students.json"
        students_patch = patch.object(main, "students", [])
        self.students = students_patch.start()
        self.addCleanup(students_patch.stop)

    def test_round_trip_preserves_chinese_names_scores_order_and_duplicates(self):
        records = [{"name": "小李", "score": 88.5}, {"name": "小李", "score": 92}]
        main.save_students(self.path, records)
        self.assertIn("小李", self.path.read_text(encoding="utf-8"))
        self.assertEqual(main.load_students(str(self.path)), records)

    def test_round_trip_preserves_empty_list(self):
        main.save_students(self.path, [])
        self.assertEqual(main.load_students(self.path), [])

    def test_missing_file_raises_file_not_found(self):
        with self.assertRaises(FileNotFoundError):
            main.load_students(self.path)

    def test_io_error_for_missing_destination_directory(self):
        with self.assertRaises(OSError):
            main.save_students(self.path / "students.json", [])

    def test_invalid_file_contents_raise_value_error(self):
        for contents in (b"{", b"\xff", b"{}", b"[{}]",
                         b'[{"name":3,"score":90}]',
                         b'[{"name":"Alice","score":true}]',
                         b'[{"name":"Alice","score":NaN}]'):
            with self.subTest(contents=contents):
                self.path.write_bytes(contents)
                with self.assertRaises(ValueError):
                    main.load_students(self.path)

    def test_invalid_records_do_not_replace_existing_file(self):
        main.save_students(self.path, [])
        with self.assertRaises(ValueError):
            main.save_students(self.path, [{"name": "Alice", "score": "90"}])
        self.assertEqual(main.load_students(self.path), [])

    def test_replace_failure_preserves_file_and_cleans_up_temporary_file(self):
        main.save_students(self.path, [])
        original_contents = self.path.read_bytes()
        with patch.object(main.os, "replace", side_effect=OSError("replace failed")):
            with self.assertRaises(OSError):
                main.save_students(self.path, [{"name": "Alice", "score": 90}])
        self.assertEqual(self.path.read_bytes(), original_contents)
        self.assertEqual(list(self.path.parent.iterdir()), [self.path])

    def test_crud_saves_only_the_first_exact_match(self):
        self.assertIsNone(main.add_student("Emma", 88, path=self.path))
        self.assertEqual(main.load_students(self.path), [{"name": "Emma", "score": 88}])
        main.add_student("Emma", 95, path=self.path)
        self.assertEqual(main.update_student_score("Emma", 90, path=self.path),
                         {"name": "Emma", "score": 90})
        self.assertEqual(main.load_students(self.path), [
            {"name": "Emma", "score": 90}, {"name": "Emma", "score": 95},
        ])
        self.assertEqual(main.delete_student("Emma", path=self.path),
                         {"name": "Emma", "score": 90})
        self.assertEqual(main.load_students(self.path), [{"name": "Emma", "score": 95}])

    def test_unmatched_changes_do_not_save(self):
        main.add_student("Emma", 88, path=self.path)
        with patch.object(main, "save_students") as save:
            self.assertIsNone(main.update_student_score("emma", 90, path=self.path))
            self.assertIsNone(main.delete_student("emma", path=self.path))
        save.assert_not_called()

    def test_failed_crud_saves_leave_memory_and_file_unchanged(self):
        main.add_student("Emma", 88, path=self.path)
        original = [{"name": "Emma", "score": 88}]
        original_record = self.students[0]
        with patch.object(main.os, "replace", side_effect=OSError("replace failed")):
            for operation, args in (
                (main.add_student, ("Bob", 92)),
                (main.update_student_score, ("Emma", 90)),
                (main.delete_student, ("Emma",)),
            ):
                with self.subTest(operation=operation.__name__):
                    with self.assertRaises(OSError):
                        operation(*args, path=self.path)
                    self.assertEqual(self.students, original)
                    self.assertIs(self.students[0], original_record)
                    self.assertEqual(main.load_students(self.path), original)

    def run_script(self):
        script = self.path.with_name("main.py")
        shutil.copyfile(main.__file__, script)
        return subprocess.run(
            [sys.executable, "-B", str(script)], capture_output=True, text=True,
        )

    def test_first_launch_seeds_and_later_launch_loads_saved_records(self):
        first_run = self.run_script()
        self.assertEqual(first_run.returncode, 0, first_run.stderr)
        seeded = main.load_students(self.path)
        self.assertEqual([student["name"] for student in seeded],
                         ["Alice", "Bob", "Charlie", "David"])

        self.students[:] = seeded
        main.add_student("Emma", 91, path=self.path)
        second_run = self.run_script()
        self.assertEqual(second_run.returncode, 0, second_run.stderr)
        self.assertIn("Emma: 91", second_run.stdout)
        self.assertEqual(main.load_students(self.path), self.students)

    def test_script_accepts_empty_file_records(self):
        main.save_students(self.path, [])
        result = self.run_script()
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(main.load_students(self.path), [])
        self.assertNotIn("平均成绩", result.stdout)
        self.assertNotIn("最高分学生", result.stdout)

    def test_script_reports_corrupt_data_without_overwriting_it(self):
        self.path.write_bytes(b"{")
        result = self.run_script()
        self.assertEqual(result.returncode, 1)
        self.assertIn("学生数据处理失败", result.stderr)
        self.assertEqual(self.path.read_bytes(), b"{")
