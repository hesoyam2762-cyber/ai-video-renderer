import React from "react";
import {useCurrentFrame} from "remotion";
import {accent,mono} from "../kit/tokens";
export function MissingFinder() {
  const elapsed=useCurrentFrame();
  const segments=["M1160 269h74","M1112 322v84","M1113 449q44 43 114 54"];
  return <div style={{position:"absolute",inset:0}}>
    <svg width="1920" height="1080">
      {segments.slice(0,Math.min(3,1+Math.floor(elapsed/12))).map((d)=><path key={d} d={d} fill="none" stroke={accent} strokeWidth={3} strokeLinecap="round"/>)}
    </svg>
    <span style={{position:"absolute",left:1238,top:223,fontFamily:mono,fontSize:29,color:accent,opacity:Math.min(1,elapsed/18)}}>CORNER OCCLUDED</span>
  </div>;
}
