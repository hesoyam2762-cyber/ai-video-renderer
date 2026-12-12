"""Render public evidence pages and isolate only their visible title block."""
from pathlib import Path
import shutil, re, sys
import concurrent.futures, json
from playwright.sync_api import sync_playwright
S={
 'coxon-exact': ('https://www.axios.com/2026/09/09/anthropic-researcher-ai-warning-interview','Anthropic whistleblower'),
 'pacing-frontier': ('https://www.pacingthefrontier.com/','Pacing the Frontier'),
 'metr-accel': ('https://metr.org/blog/2026-11-05-anthropic-ai-rd-acceleration-assessment/','Independent Assessment'),
 'amodei-nov30': ('https://darioamodei.com/post/we-must-pace-the-frontier-part-2','We Must Pace the Frontier'),
 'openai-nov30': ('https://openai.com/index/people-must-remain-in-control-of-the-future/','People must remain in control'),
 'openai-aug26': ('https://openai.com/index/hugging-face-incident-and-the-road-ahead/','Hugging Face incident'),
 'amodei-sep12': ('https://darioamodei.com/post/we-must-pace-the-frontier','We Must Pace the Frontier'),
 'aisi-aug04': ('https://www.aisi.gov.uk/blog/incident-report-unsanctioned-agent-behaviour-during-cyber-testing','Incident Report'),
 'anthropic-oct23': ('https://www.anthropic.com/research/alignment-assessment-ukaisi','alignment assessment'),
 'redwood-metr': ('https://www.redwoodresearch.org/research/hugging-face-incident','Brief independent investigation'),
 'huggingface': ('https://huggingface.co/blog/security-incident-july-2026','Security incident disclosure'),
}
def capture(entry):
 key,(url,needle)=entry
 try:
  with sync_playwright() as pw:
   browser=pw.chromium.launch(executable_path=shutil.which('google-chrome'),headless=True,args=['--no-sandbox','--disable-dev-shm-usage'])
   page=browser.new_page(viewport={'width':1300,'height':1000},device_scale_factor=1)
   page.goto(url,wait_until='domcontentloaded',timeout=29000)
   h=page.locator('h1').filter(has_text=re.compile(needle,re.I)).first
   h.wait_for(timeout=12000);h.scroll_into_view_if_needed()
   rect=h.bounding_box(); heading=h.inner_text()
   if rect is None or rect['width']<80:raise ValueError('no substantial visible authentic heading')
   # Capture the heading's surrounding surface, not incident instructions in the article body.
   h.screenshot(path='source-'+key+'.png',timeout=12000,animations='disabled')
   browser.close()
   return key,url,heading,rect
 except Exception as e:
  return key,url,type(e).__name__,str(e)[:200]
if __name__=='__main__':
 with concurrent.futures.ThreadPoolExecutor(max_workers=3) as pool:
  chosen={x:S[x] for x in sys.argv[1:]} if len(sys.argv)>1 else S
  results=list(pool.map(capture,chosen.items()))
 Path('capture.json').write_text(json.dumps(results,indent=2,ensure_ascii=False)+'\n')
 print(json.dumps(results,indent=2,ensure_ascii=False))
 if any(not isinstance(row[3],dict) for row in results): raise SystemExit('One or more genuine heading crops unavailable')
