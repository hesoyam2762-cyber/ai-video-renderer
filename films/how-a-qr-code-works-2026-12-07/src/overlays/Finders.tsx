import React from "react";
import {useCurrentFrame} from "remotion";
import {accent, mono} from "../kit/tokens";
export function Finders() {
  const tick=useCurrentFrame();
  const anchors=[[1163,337,1,1],[1582,340,-1,1],[1178,688,1,-1]];
  return <svg viewBox="0 0 1920 1080" width="1920" height="1080" style={{position:"absolute"}}>
    {anchors.map(([x,y,dx,dy],i)=>{
      const length=67*Math.min(1,Math.max(0,tick-i*8)/13);
      return <polyline key={i} points={`${x+dx*length},${y} ${x},${y} ${x},${y+dy*length}`} fill="none" stroke={accent} strokeWidth={4}/>;
    })}
    {tick>15 && <text x="1283" y="214" fontFamily={mono} fontSize={27} fill={accent}>FINDER PATTERNS</text>}
  </svg>;
}
