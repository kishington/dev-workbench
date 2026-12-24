"""Tests for command-line argument parsing."""

import unittest

from workbench.cli import build_parser


class CliParserTests(unittest.TestCase):
    def test_doctor_arguments(self) -> None:
        args = build_parser().parse_args(["doctor"])
        self.assertEqual(args.command, "doctor")

    def test_status_arguments_defaults(self) -> None:
        args = build_parser().parse_args(["status"])
        self.assertEqual(args.command, "status")
        self.assertIsNone(args.repos)

    def test_status_arguments_with_repos(self) -> None:
        args = build_parser().parse_args(["status", "--repo", "/tmp/a", "--repo", "/tmp/b"])
        self.assertEqual(args.command, "status")
        self.assertEqual([str(p) for p in args.repos], ["/tmp/a", "/tmp/b"])

    def test_task_create_arguments(self) -> None:
        args = build_parser().parse_args(["task", "create", "Build the package"])
        self.assertEqual(args.command, "task")
        self.assertEqual(args.task_command, "create")
        self.assertEqual(args.description, "Build the package")

    def test_task_list_arguments(self) -> None:
        args = build_parser().parse_args(["task", "list"])
        self.assertEqual(args.task_command, "list")

    def test_task_show_arguments(self) -> None:
        args = build_parser().parse_args(["task", "show", "abc123"])
        self.assertEqual(args.task_command, "show")
        self.assertEqual(args.task_id, "abc123")


if __name__ == "__main__":
    unittest.main()
