import json
import sys
import unittest
from pathlib import Path
from unittest.mock import Mock

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import retention


class RetentionTests(unittest.TestCase):
    def setUp(self):
        self.api = Mock()
        self.execute = self.api.reports.return_value.query.return_value.execute
        self.video = dict(video_id="abc", duration_sec=2400, title="A | B",
                          chapter_starts_sec=[0, 240, 480])

    def run_query(self):
        return retention.collect(self.api, self.video, "2026-12-12", "2026-12-26")

    def test_curve(self):
        names = ["relativeRetentionPerformance", "elapsedVideoTimeRatio", "audienceWatchRatio"]
        self.execute.return_value = dict(columnHeaders=[dict(name=n) for n in names],
                                         rows=[[.5, i/100, 1.1-i/100] for i in range(100, 0, -1)])
        result = json.loads(json.dumps(self.run_query()))
        self.assertEqual(self.api.reports.return_value.query.call_args.kwargs["filters"], "video==abc")
        self.assertEqual(len(result["curve"]), 100)
        self.assertEqual(result["checkpoints_sec"]["30"], dict(value=1.0875, estimated=True))
        self.assertFalse(result["checkpoints_sec"]["600"]["estimated"])
        self.assertAlmostEqual(result["transitions"][0]["before"]["value"], 1.01)
        output = retention.report([dict(self.video, retention_lifetime=result)])
        self.assertIn("A ｜ B", str(output))
        self.assertIn("4:00", str(output))

    def test_short_and_sparse(self):
        curve = [dict(elapsedVideoTimeRatio=x, audienceWatchRatio=0) for x in (.01, .03)]
        for t in (0, .02, .04):
            self.assertIsNone(retention.sample(curve, t))
        self.assertEqual(retention.pct(retention.sample(curve, .01)), "0.0%")

    def test_missing(self):
        self.assertEqual(retention.report([self.video]), [])
        self.execute.return_value = {}
        self.assertEqual(self.run_query()["status"], "no_data")
        self.execute.side_effect = TimeoutError()
        self.assertEqual(self.run_query()["status"], "error")

    def test_chapters(self):
        self.assertEqual(retention.chapters("00:00 First\n[03:21] Next\n1:00:01 More", 4000), [0,201,3601])
        for bad in ("", "1:30", "0:00\n0:00", "0:00\n9:00"):
            self.assertEqual(retention.chapters(bad, 300), [])
