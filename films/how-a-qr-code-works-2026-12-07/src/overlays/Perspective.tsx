import React from "react";
import {interpolate,useCurrentFrame} from "remotion";
import {accent,mono} from "../kit/tokens";
export function Perspective() {
  const value=interpolate(useCurrentFrame(),[0,30],[0,1],{extrapolateRight:"clamp"});
  return <figure style={{margin:0,position:"absolute",left:160,top:241,width:630,height:600}}>
    <svg viewBox="0 0 630 600" style={{width:"100%",height:"100%"}}>
      <polygon points="84,43 555,152 514,546 43,493" fill="#2737c90c" stroke={accent} strokeWidth={3} pathLength={1} strokeDasharray={1} strokeDashoffset={1-value}/>
    </svg>
    <figcaption style={{position:"absolute",left:392,top:604,color:"white",fontFamily:mono,fontSize:27,opacity:value}}>PERSPECTIVE MAP</figcaption>
  </figure>;
}
