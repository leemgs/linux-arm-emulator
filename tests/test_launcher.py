"""Offline tests for start.sh: no QEMU, networking setup or sudo is executed."""

import os
from pathlib import Path
import pty
import shutil
import subprocess
import tempfile
import termios
import unittest


LAUNCHER = Path(__file__).resolve().parent.parent / "start.sh"


class LauncherTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        shutil.copy2(LAUNCHER, self.root / "start.sh")
        platform = self.root / "platform"
        platform.mkdir()
        for image in ("rootfs-u1404.ext4", "rootfs-t30.ext4"):
            (platform / image).touch()

        bin_dir = self.root / "bin"
        bin_dir.mkdir()
        self.env = dict(os.environ, TERM="xterm",
                        PATH=str(bin_dir) + os.pathsep + os.environ["PATH"],
                        QEMU_ARGS=str(self.root / "qemu-args"),
                        QEMU_STATUS="0", TAP_STATUS="0")
        self.stub(bin_dir / "ifconfig",
                  '[[ "$*" == tap0 ]] || exit 13\nexit "$TAP_STATUS"')
        self.stub(bin_dir / "qemu-system-arm",
                  'printf "%s\\n" "$@" > "$QEMU_ARGS"\nexit "$QEMU_STATUS"')

    def stub(self, path, content):
        path.write_text("#!/usr/bin/env bash\n" + content + "\n")
        path.chmod(0o755)

    def run_launcher(self, *args, input_text=""):
        return subprocess.run(
            ["bash", "start.sh", *args], cwd=self.root, env=self.env,
            input=input_text, text=True, capture_output=True, timeout=5,
        )

    def test_quit_without_terminal(self):
        result = self.run_launcher("q")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stderr, "")

    def test_invalid_argument(self):
        result = self.run_launcher("bad")
        self.assertEqual(result.returncode, 2)
        self.assertIn("Invalid menu choice", result.stderr)

    def test_menu_reprompts_and_eof_exits(self):
        result = self.run_launcher(input_text="bad\nQ\n")
        self.assertEqual(result.returncode, 0)
        self.assertIn("Invalid menu choice", result.stderr)
        self.assertEqual(self.run_launcher().returncode, 1)

    def test_qemu_failure_is_propagated_for_each_image(self):
        self.env["QEMU_STATUS"] = "42"
        for menu, image in [
            ("1", "rootfs-u1404.ext4"), ("2", "rootfs-t30.ext4")
        ]:
            with self.subTest(menu=menu):
                result = self.run_launcher(menu)
                self.assertEqual(result.returncode, 42, result.stderr)
                args = Path(self.env["QEMU_ARGS"]).read_text().splitlines()
                self.assertIn(f"file=./platform/{image},if=sd,format=raw,cache=writeback", args)
                self.assertIn("tap,ifname=tap0,script=no", args)

    def test_missing_tap_does_not_start_qemu(self):
        self.env["TAP_STATUS"] = "1"
        result = self.run_launcher("1")
        self.assertEqual(result.returncode, 1)
        self.assertIn("Menu 1 or 2", result.stdout)
        self.assertFalse(Path(self.env["QEMU_ARGS"]).exists())

    def test_terminal_settings_are_restored_on_quit(self):
        master_fd, slave_fd = pty.openpty()
        self.addCleanup(os.close, master_fd)
        self.addCleanup(os.close, slave_fd)
        before = termios.tcgetattr(slave_fd)
        result = subprocess.run(
            ["bash", "start.sh", "q"], cwd=self.root, env=self.env,
            stdin=slave_fd, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
            timeout=5,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(termios.tcgetattr(slave_fd), before)


if __name__ == "__main__":
    unittest.main()
