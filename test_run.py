import hashlib
import json
import tempfile
import unittest
from pathlib import Path
import run

class SolutionTests(unittest.TestCase):
    def test_docker_build_context_excludes_private_outputs(self):
        import io, runpy, shutil, sys, tarfile
        from unittest.mock import patch
        with tempfile.TemporaryDirectory() as tmp:
            target = Path(tmp) / "package"
            target.mkdir()
            source = Path(__file__).resolve().parent
            manifest = json.loads((source / "manifest.json").read_text())
            names = ["manifest.json", *manifest["files"]]
            for name in names:
                shutil.copyfile(source / name, target / name)
            (target / "private.csv").write_text("Private fixture; excluded from image context")
            (target / "output").mkdir()
            (target / "output" / "report.md").write_text("Private generated result")
            calls = []
            def capture(command, **kwargs):
                calls.append((command, kwargs))
            with patch.object(sys, "argv", ["deploy.py", "--execute"]), patch("subprocess.run", side_effect=capture):
                runpy.run_path(str(target / "deploy.py"), run_name="__main__")
            self.assertEqual(len(calls), 2)
            self.assertEqual(calls[0][0][:2], ["docker", "build"])
            with tarfile.open(fileobj=io.BytesIO(calls[0][1]["input"])) as archive:
                self.assertEqual(set(archive.getnames()), set(names))
                self.assertNotIn("private.csv", archive.getnames())
                self.assertNotIn("output/report.md", archive.getnames())

    def test_input_is_not_overwritten(self):
        with tempfile.TemporaryDirectory() as tmp:
            input_file = Path(tmp) / "report.md"
            source = Path(__file__).with_name("sample.csv").read_bytes()
            input_file.write_bytes(source)
            with self.assertRaisesRegex(ValueError, "overwrite"):
                run.execute(input_file, Path(tmp))
            self.assertEqual(input_file.read_bytes(), source)

    def test_user_input_origin_and_hash(self):
        with tempfile.TemporaryDirectory() as tmp:
            input_file = Path(tmp) / "customer.csv"
            source = Path(__file__).with_name("sample.csv").read_bytes()
            input_file.write_bytes(source)
            run.execute(input_file, Path(tmp) / "results")
            receipt = json.loads((Path(tmp) / "results/provenance.json").read_text())
            self.assertEqual(receipt["data_origin"], "user_supplied_not_verified")
            self.assertEqual(receipt["input"]["sha256"], hashlib.sha256(source).hexdigest())

    def test_sample_and_hash_receipts(self):
        with tempfile.TemporaryDirectory() as tmp:
            output = Path(tmp)
            result = run.execute(Path(__file__).with_name("sample.csv"), output)
            self.assertTrue(result["metrics"])
            receipt = json.loads((output / "provenance.json").read_text())
            self.assertEqual(receipt["solution_id"], run.SOLUTION_ID)
            self.assertEqual(receipt["data_origin"], "bundled_synthetic")
            for name, digest in receipt["outputs"].items():
                self.assertEqual(hashlib.sha256((output / name).read_bytes()).hexdigest(), digest)
            self.assertTrue(receipt["source_files"]["run.py"])

    def test_known_drop_excludes_current_from_baseline(self):
        from datetime import date,timedelta
        rows=[{"date":(date(2026,1,1)+timedelta(days=i)).isoformat(),"segment":"a","value":"10"} for i in range(20)]
        rows.append({"date":"2026-01-21","segment":"a","value":"5"})
        result=run.analyze(rows)
        self.assertEqual(result["metrics"]["anomalies"],1)
        self.assertEqual(result["checks"][0]["baseline_median"],10)
        self.assertEqual(result["checks"][0]["history_rows"],14)

    def test_stable_series_has_no_alert(self):
        from datetime import date,timedelta
        rows=[{"date":(date(2026,1,1)+timedelta(days=i)).isoformat(),"segment":"a","value":"0"} for i in range(20)]
        self.assertEqual(run.analyze(rows)["metrics"]["anomalies"],0)

if __name__ == "__main__":
    unittest.main()
