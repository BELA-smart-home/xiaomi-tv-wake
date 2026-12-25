import contextlib
import io
import socket
import unittest
from unittest.mock import patch

from tools import probe


class ProbeTests(unittest.TestCase):
    @patch("tools.probe.socket.create_connection")
    def test_reachable_closes_connection(self, connect):
        result = probe.probe("example.invalid", 1.5)
        self.assertEqual(result.status, "reachable")
        connect.assert_called_once_with(("example.invalid", 6465), timeout=1.5)
        connect.return_value.__exit__.assert_called_once()
        connect.return_value.send.assert_not_called()
        connect.return_value.sendall.assert_not_called()

    @patch("tools.probe.socket.create_connection")
    def test_expected_failures(self, connect):
        for error, expected in [
            (ConnectionRefusedError(), "refused"),
            (TimeoutError(), "timeout"),
            (socket.gaierror(), "name-resolution-error"),
            (OSError(), "network-error"),
        ]:
            with self.subTest(expected=expected):
                connect.side_effect = error
                self.assertEqual(probe.probe("example.invalid").status, expected)

    @patch("tools.probe.time.sleep")
    @patch("tools.probe.probe")
    def test_samples_and_output_redaction(self, attempt, sleep):
        attempt.side_effect = [probe.Result("timeout", 2000), probe.Result("reachable", 15)]
        output = io.StringIO()
        with contextlib.redirect_stdout(output):
            code = probe.main(["example.invalid", "--samples", "2"])
        self.assertEqual(code, 0)
        self.assertEqual(attempt.call_count, 2)
        sleep.assert_called_once_with(5.0)
        self.assertIn("status=timeout", output.getvalue())
        self.assertIn("status=reachable", output.getvalue())
        self.assertNotIn("example.invalid", output.getvalue())

    @patch("tools.probe.probe", return_value=probe.Result("refused", 4))
    def test_no_reachable_samples(self, _attempt):
        with contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(probe.main(["example.invalid"]), 1)

    def test_invalid_bounds(self):
        for extra in [["--samples", "0"], ["--samples", "61"], ["--timeout", "nan"],
                      ["--timeout", "11"], ["--interval", "0"]]:
            with self.subTest(extra=extra), contextlib.redirect_stderr(io.StringIO()):
                with self.assertRaises(SystemExit) as exc:
                    probe.main(["example.invalid", *extra])
                self.assertEqual(exc.exception.code, 2)


if __name__ == "__main__":
    unittest.main()
