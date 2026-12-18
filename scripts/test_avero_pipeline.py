#!/usr/bin/env python3
"""Credential-free editorial and parallel-render regression tests."""
import copy,json,os,tempfile,unittest
from pathlib import Path
from unittest.mock import patch
import check_avero_edit
from check_avero_edit import validate
from align_avero_narration import align,words
from render_avero_shards import cloud,count,ff,ranges,probe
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
    def test_pre_render_with_mix_never_rechecks_steps_six_and_seven(self):
        with tempfile.TemporaryDirectory() as d:
            base=Path(d);report=base/"gate.json"
            args=["gate","plan.json","review.json","words.json","voice.wav","sections.json","visual.mp4",str(report),"--mix","mix.wav"]
            streams={"streams":[{"width":1920,"height":1080,"r_frame_rate":"30/1","avg_frame_rate":"30/1","nb_frames":"30"}]}
            with (patch("sys.argv",args),
                  patch.object(check_avero_edit,"timeline",return_value=([],1.0)),
                  patch.object(check_avero_edit,"read",side_effect=[{}, {}, {"mix_sha256":"same"}]),
                  patch.object(check_avero_edit,"sha",return_value="same"),
                  patch.object(check_avero_edit.subprocess,"check_output",return_value=json.dumps(streams)),
                  patch.object(check_avero_edit,"validate",return_value={"frames":30}),
                  patch.object(check_avero_edit,"valid_mix") as mix_check,
                  patch.object(check_avero_edit,"check_avero41",side_effect=AssertionError("second percentage gate"))):
                check_avero_edit.main();mix_check.assert_called_once()
            self.assertEqual(json.loads(report.read_text()),{"frames":30})
    def test_alignment_not_invented(self):
        r,q=align(words("brush touches glass"),[{"word":"brush","start":0,"end":.1},{"word":"glass","start":.5,"end":.7}],1)
        self.assertIsNone(r[1]["start"]);self.assertAlmostEqual(q,2/3)
    def test_ranges(self):
        def plan(n):
            return [{"start_frame":0,"end_frame":n,"render_weight":1}]
        a=ranges(29344,plan(29344))
        self.assertEqual(len(a),20);self.assertEqual(sum(r["frames"] for r in a),29344)
        self.assertEqual(len(ranges(282,plan(282),12)),12)
        short=ranges(7,plan(7))
        self.assertEqual(len(short),7)
        self.assertTrue(all(x['frames']==1 for x in short))
        for x,y in zip(a,a[1:]):self.assertEqual(x["start"]+x["frames"],y["start"])
    def test_ranges_are_weighted(self):
        p=[{"start_frame":0,"end_frame":40,"render_weight":5},{"start_frame":40,"end_frame":80,"render_weight":1}]
        a=ranges(80,p,2)
        self.assertLess(a[0]["frames"],40)
        self.assertEqual(sum(x["frames"] for x in a),80)
    @unittest.skipIf(os.getenv("AVERO_DOC_CI")=="1","Run audiovisual tests on the cloud computer, not GitHub Actions")
    def test_cloud_render_and_resume(self):
        with tempfile.TemporaryDirectory() as d:
            base=Path(d);src=base/"source.mp4";voice=base/"voice.wav";mix=base/"mix.wav";out=base/"final.mp4";plan=base/"plan.json";parts=base/"private-checkpoint"
            ff("-f","lavfi","-i","testsrc2=s=1920x1080:r=30","-c:v","libx264","-preset","ultrafast","-threads",2,"-frames:v",40,src)
            ff("-f","lavfi","-i","sine=frequency=440:sample_rate=24000","-af","atrim=end_sample=32000","-c:a","pcm_s16le",voice)
            ff("-f","lavfi","-i","sine=frequency=440:sample_rate=48000","-af","atrim=end_sample=64000","-c:a","pcm_s16le",mix)
            plan.write_text(json.dumps({"shots":[{"start_frame":0,"end_frame":40,"render_weight":1,"anchors":[{"frame":20}]}]}))
            cloud(src,plan,voice,out,mix,parts,3,min(2,os.cpu_count() or 1))
            self.assertEqual(count(out),40)
            self.assertEqual(len(probe(out)),2)
            mtimes={f.name:f.stat().st_mtime_ns for f in parts.glob("part-*.mp4")}
            self.assertEqual(len(mtimes),3)
            cloud(src,plan,voice,out,mix,parts,3,min(2,os.cpu_count() or 1))
            self.assertEqual(mtimes,{f.name:f.stat().st_mtime_ns for f in parts.glob("part-*.mp4")})
if __name__=="__main__":unittest.main()
