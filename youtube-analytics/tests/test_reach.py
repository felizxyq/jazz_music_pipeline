import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import Mock
import gzip

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import reach

D = "2026-12-25"
HEADER = b"date,channel_id,video_id,traffic_source_type,traffic_source_detail,video_thumbnail_impressions,video_thumbnail_impressions_ctr\n"
CSV = HEADER + b"20261225,c,v,7,Abcdefg1234,2,0.5\n20261225,c,v,7,,8,0\n20261225,c,v,5,private,100,0.03\n"


class ReachTests(unittest.TestCase):
    def test_sources(self):
        r = reach.parse(gzip.compress(CSV), "c", D, True)
        self.assertEqual(r["v"]["7"], [10, 1])
        self.assertEqual(r["v"]["video:Abcdefg1234"], [2, 1])
        self.assertNotIn("private", str(r))
        self.assertEqual(reach.parse(CSV, "other", D, True), {})
        self.assertEqual(reach.scale([r]), 100)

    def test_weighted(self):
        r = reach.parse(CSV, "c", D, False)
        self.assertEqual(reach.aggregate([r["v"]["all"]],100)["ctr_pct"], 3.6364)
        self.assertEqual(reach.scale([{"v":{"all":[20,100]}}]), 1)
        self.assertIsNone(reach.aggregate([[30,None]],100)["ctr_pct"])
        self.assertIsNone(reach.aggregate([[1000,50]],None)["ctr_pct"])

    def test_dates(self):
        days = {f"2026-12-{i}":{"v":{"all":[10,1]}} for i in [24,25,26]}
        v = dict(video_id="v",published_at="2026-12-25T00:42:22Z")
        self.assertEqual(reach.first_days(days, v,100)["impressions"],30)
        del days[D]
        self.assertIsNone(reach.first_days(days,v,100))

    def test_create(self):
        client = Mock()
        client.get.return_value.json.side_effect = [{"nextPageToken":"p"},{}]
        client.post.return_value.json.return_value = {"id":"a"}
        self.assertEqual(reach.job(client,reach.TYPES[0]),"a")
        client.post.assert_called_once()

    def test_backfill_and_cache(self):
        client = Mock()
        kind = reach.TYPES[0]
        r = dict(startTime=D+"T08:00:00Z",createTime="2",downloadUrl=reach.BASE+"media/2")
        def get(url,**kwargs):
            resp = Mock()
            resp.json.return_value = {"jobs":[dict(id="j",reportTypeId=kind)]} if url.endswith("jobs") else {
                "reports":[r,dict(r,createTime="1",downloadUrl="invalid")]}
            resp.content = CSV
            return resp
        client.get.side_effect = get
        with tempfile.TemporaryDirectory() as d:
            for version in ("2","2","3"):
                r["createTime"] = version
                self.assertEqual(reach.sync(client,kind,Path(d),"c"),"ok")
            self.assertEqual(len(list(Path(d).glob("*.json"))),1)
            self.assertEqual(client.get.call_count,8)
            client.post.assert_not_called()
        self.assertEqual(reach.render({}),[])
