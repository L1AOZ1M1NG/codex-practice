import unittest
from unittest.mock import patch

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
