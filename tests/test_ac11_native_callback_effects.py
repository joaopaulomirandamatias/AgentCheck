import importlib.util
from pathlib import Path
import sqlite3
from tempfile import TemporaryDirectory
import unittest

path = Path(__file__).resolve().parents[1] / "experiments/ac11-native-callback-effects/trial.py"
spec = importlib.util.spec_from_file_location("callback_trial", path)
trial = importlib.util.module_from_spec(spec)
spec.loader.exec_module(trial)


class CallbackTests(unittest.TestCase):
    def test_transaction_effects(self):
        for mode, count, raises in (("commit", 1, False), ("noop", 0, False),
                                    ("rollback_error", 0, True), ("commit_error", 1, True)):
            with self.subTest(mode=mode), TemporaryDirectory() as directory:
                db = Path(directory) / "test.sqlite"
                with sqlite3.connect(db) as writer:
                    writer.executescript("""
                        CREATE TABLE resource (operation TEXT NOT NULL);
                        CREATE TABLE observed (operation TEXT NOT NULL);
                        CREATE TRIGGER capture AFTER INSERT ON resource BEGIN
                            INSERT INTO observed VALUES (NEW.operation);
                        END;
                    """)
                    if raises:
                        with self.assertRaises(RuntimeError):
                            trial.callback(mode, writer, "synthetic-op")
                    else:
                        trial.callback(mode, writer, "synthetic-op")
                self.assertEqual(trial.observe(db), count)
                writer.close()

    def test_callback_rejects_unknown_input(self):
        with sqlite3.connect(":memory:") as writer:
            for mode, op in (("unknown", "synthetic-op"), ("commit", "unexpected")):
                with self.subTest(mode=mode, op=op), self.assertRaises(ValueError):
                    trial.callback(mode, writer, op)

    def test_observer_rejects_unexpected_row(self):
        with TemporaryDirectory() as directory:
            db = Path(directory) / "test.sqlite"
            with sqlite3.connect(db) as writer:
                writer.execute("CREATE TABLE observed (operation TEXT)")
                writer.execute("INSERT INTO observed VALUES ('unexpected')")
            with self.assertRaises(ValueError):
                trial.observe(db)
            writer.close()

    def test_frozen_inventory(self):
        self.assertEqual(tuple(trial.EXPECTED), ("N01", "N02", "N03", "N04", "N05"))
        self.assertEqual(len(trial.EXPECTED), len(trial.MODES))
        self.assertEqual(trial.EXPECTED["N03"][-1], 0)
        self.assertEqual(trial.EXPECTED["N04"][-1], 1)
