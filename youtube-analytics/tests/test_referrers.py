import datetime as dt
import sys
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import Mock

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import referrers


class ReferrerTests(unittest.TestCase):
    def setUp(self):
        self.now = dt.datetime.fromisoformat("2026-12-27T09:00:00+00:00")
        self.api = Mock()
        self.query = self.api.reports.return_value.query
        self.execute = self.query.return_value.execute
        self.v = dict(video_id="target", title="T | x", privacy_status="public",
                      published_at="2026-12-17T03:00:00Z")

    def test_first_seven_pacific_dates_and_filter(self):
        self.execute.side_effect = [{"rows": [["RELATED_VIDEO", 23, 51]]},
                                    {"rows": [["12345678901", 5, 12], ["unknown", 3, 5]]}]
        result = referrers.collect(self.api, self.v, self.now)
        self.assertEqual((result["start"], result["end"]), ("2026-12-16", "2026-12-22"))
        self.assertTrue(result["mature"])
        self.assertEqual(len(result["sources"]), 1)
        self.assertEqual(self.query.call_args.kwargs["maxResults"], 25)
        self.assertEqual(self.query.call_args.kwargs["filters"],
                         "video==target;insightTrafficSourceType==RELATED_VIDEO")

    def test_missing_and_failed_detail(self):
        self.execute.side_effect = [{}, {"rows": [["RELATED_VIDEO", 23, 51]]}, TimeoutError()]
        self.assertEqual(referrers.collect(self.api, self.v, self.now)["status"], "no_data")
        result = referrers.collect(self.api, self.v, self.now)
        self.assertEqual(result["views"], 23)
        self.assertEqual(result["status"], "error")

    def test_new_upload(self):
        self.v["published_at"] = "2026-12-27T08:30:00Z"
        self.assertEqual(referrers.collect(self.api, self.v, self.now)["status"], "pending")
        self.query.assert_not_called()

    def test_shared_source_and_missing_metadata(self):
        data = Mock()
        data.videos.return_value.list.return_value.execute.return_value = {"items": [
            dict(id="12345678901", status=dict(privacyStatus="public"),
                 snippet=dict(channelId="outside", title="Music", channelTitle="C"))]}
        self.execute.side_effect = [{"rows": [["RELATED_VIDEO", 10, 30]]},
                                    {"rows": [["12345678901", 5, 12], ["12345678902", 2, 7]]}] * 2
        videos = [self.v, dict(self.v, video_id="second")]
        catalog = referrers.attach(self.api, data, videos, self.now)
        data.videos.return_value.list.assert_called_once()
        self.assertIsNone(videos[0]["suggested_first_week"]["sources"][1]["video_id"])
        snap = dict(videos=videos, channel=dict(channel_id="own"), suggested_catalog=catalog)
        with TemporaryDirectory() as directory:
            tags = Path(directory) / "source_styles.csv"
            self.assertIn("证据不足", str(referrers.report(snap, tags)))
            tags.write_text("video_id,style\n12345678901,anime\n", encoding="utf-8")
            report = str(referrers.report(snap, tags))
            self.assertIn("重复来源频道数：1", report)
            self.assertIn("5/10", report)
            videos[1]["suggested_first_week"]["mature"] = False
            self.assertIn("证据不足", str(referrers.report(snap, tags)))
            self.assertEqual(referrers.report(dict(videos=[{}]), tags), [])
