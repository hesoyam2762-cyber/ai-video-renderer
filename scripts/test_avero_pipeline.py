#!/usr/bin/env python3
"""Credential-free editorial and parallel-render regression tests."""
import copy,json,tempfile,unittest
from pathlib import Path
from check_avero_edit import validate
from align_avero_narration import align,words
from render_avero_shards import assemble,count,ff,ranges,shard
class Gate(unittest.TestCase):
    def records(self):
        timing=[{"word":"touches","start":1.0,"end":1.25},{"word":"glass","start":2.1,"end":2.2}]
        source={"origin":"external_video","source_id":"original-brush-take","sha256":"1"*64,"source_url":"https://example.com/asset/01.mp4","license":"CC BY 4.0","credit":"Example author","native_size":[1920,1080],"placed_size":[1920,1080]}
        a={"id":"cut-a","start_frame":0,"end_frame":60,"kind":"external_video","visual_signature":"real-bristle-contact","what_viewer_sees":"Brush bristles meet the pane","why_this_matches":"Exactly on touches","anchors":[{"word_index":0,"word":"touches","frame":31}],"sources":[source]}
        b={"id":"cut-b","start_frame":60,"end_frame":100,"kind":"motion","visual_signature":"explain-transfer-in-cross-section","what_viewer_sees":"Paint on glass","why_this_matches":"Pane remains visible","anchors":[{"word_index":1,"word":"glass","frame":64}],"motion":{"method":"layered_2_5d","design_id":"cutaway","motion_signature":"cross-section-and-reveal","layers":["pane","brush-bristles","wet-edge-and-shadow"]}}
        p={"schema":1,"fps":30,"frame_count":100,"shots":[a,b]}
        review={"schema":1,"reviewer":"test","visual_sha256":"a","plan_sha256":"b","words_sha256":"c","semantic_sync":True,"perceived_uniqueness":True,"source_quality":True,"shots":[{"id":s["id"],"matches_narration":True,"visually_distinct":True,"observation":s["what_viewer_sees"]} for s in p["shots"]]}
        return p,review,timing
    def apply(self,p,r,t):return validate(p,r,t,100,"a","b","c",False)
    def test_pass_and_deliberate_anchor_failure(self):
        p,r,t=self.records()
        self.assertEqual(self.apply(p,r,t)["layered_2_5d_shots"],1)
        p["shots"][0]["anchors"][0]["frame"]=9
        with self.assertRaisesRegex(ValueError,"outside spoken-word window"):self.apply(p,r,t)
    def test_duplicate_source_even_with_different_export_hash(self):
        p,r,t=self.records()
        b=p["shots"][1];b.update(kind="external_video",sources=copy.deepcopy(p["shots"][0]["sources"]));b["sources"][0]["sha256"]="2"*64
        with self.assertRaisesRegex(ValueError,"reused original source"):self.apply(p,r,t)
    def test_duplicate_perceived_signature(self):
        p,r,t=self.records()
        p["shots"][1]["visual_signature"]=p["shots"][0]["visual_signature"]
        with self.assertRaisesRegex(ValueError,"visual concept repeated"):self.apply(p,r,t)
    def test_stale_review(self):
        p,r,t=self.records();r["plan_sha256"]="other"
        with self.assertRaisesRegex(ValueError,"not for this exact cut"):self.apply(p,r,t)
    def test_long_form_all_flat_motion_passes_without_25d(self):
        p,r,t=self.records()
        a,b=p["shots"]
        a["end_frame"]=33
        b["start_frame"]=33
        b["motion"].update(method="layered_2d",layers=["cutout"])
        result=validate(p,r,t,100,"a","b","c",True)
        self.assertEqual(result["layered_2_5d_shots"],0)
        self.assertEqual(result["external_video_fraction"],.33)
        b["motion"]["layers"]=[]
        with self.assertRaisesRegex(ValueError,"2D motion needs named layers"):
            validate(p,r,t,100,"a","b","c",True)
    def test_alignment_not_invented(self):
        r,q=align(words("brush touches glass"),[{"word":"brush","start":0,"end":.1},{"word":"glass","start":.5,"end":.7}],1)
        self.assertIsNone(r[1]["start"]);self.assertAlmostEqual(q,2/3)
    def test_ranges(self):
        a=ranges(29344)
        self.assertEqual(len(a),20);self.assertEqual(sum(r["frames"] for r in a),29344)
        self.assertEqual(len(ranges(282)),20)
        short=ranges(7)
        self.assertEqual(len(short),7)
        self.assertTrue(all(x['frames']==1 for x in short))
        for x,y in zip(a,a[1:]):self.assertEqual(x["start"]+x["frames"],y["start"])
    def test_a_real_twenty_shard_join(self):
        with tempfile.TemporaryDirectory() as d:
            base=Path(d);src=base/"source.mp4";voice=base/"voice.wav";out=base/"final.mp4";plan=base/"plan.json"
            ff("-f","lavfi","-i","testsrc2=s=1920x1080:r=30:d=15.033333","-c:v","libx264","-preset","ultrafast","-threads",2,"-frames:v",451,src)
            ff("-f","lavfi","-i","sine=frequency=440:sample_rate=24000:duration=15.033333","-c:a","pcm_s16le",voice)
            a=ranges(count(src));self.assertEqual(len(a),20)
            plan.write_text(json.dumps({"shots":[{"start_frame":x["start"],"end_frame":x["start"]+x["frames"],"anchors":[{"frame":x["start"]+min(5,x["frames"]-1)}]} for x in a]}))
            for x in a:shard(src,x["start"],x["frames"],base/f"part-{x['index']:03}.mp4")
            assemble(base,src,voice,plan,out);self.assertEqual(count(out),451)
if __name__=="__main__":unittest.main()
