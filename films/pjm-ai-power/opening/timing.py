"""Build a review-only 51-second edit from measured speech in the cleared voice take."""
import json, math, sys
from pathlib import Path
root=Path(__file__).resolve().parent
evidence=json.loads(Path(sys.argv[1]).read_text())
words=evidence['words']
def frame(index,expected):
    w=words[index]
    if w['word']!=expected or w.get('start') is None:raise ValueError((index,expected,w))
    return round(w['start']*30)
starts=[
 ('rack',0,'a'),('meter',6,'kilowatt'),('street',11,'so'),('report',25,'in'),
 ('paper',49,'bidding'),('relief',58,"what's"),('hidden',69,'and'),('fire',81,'imagine'),
 ('power',101,'the'),('hydro',107,'it'),('flyer',117,'when'),('meter-return',124,'its'),
 ('question',132,'the'),('wide',138,'that')]
cuts=[{'id':n,'start':0 if i==0 else frame(i,word),'spoken_word':word,'word_index':i} for n,i,word in starts]
cuts[-1]['start'] += 2  # Allow the sentence turn to lead the return to the generator hall.
for i,row in enumerate(cuts):row['end']=cuts[i+1]['start'] if i+1<len(cuts) else 1532
anchors={word:frame(i,word) for i,word in [(2,'center'),(54,'deadline'),(65,'june'),(149,'once')]}
(root/'schedule.json').write_text(json.dumps(dict(fps=30,frames=1532,anchors=anchors,shots=cuts),indent=2)+'\n')
