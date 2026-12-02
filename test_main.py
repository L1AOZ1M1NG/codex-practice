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
