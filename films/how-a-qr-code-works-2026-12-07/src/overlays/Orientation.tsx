import React from "react";
import {AbsoluteFill,useCurrentFrame,interpolate} from "remotion";
import {accent,mono} from "../kit/tokens";
export function Orientation() {
  const frame=useCurrentFrame();
  const extent=interpolate(frame,[4,34],[0,625],{extrapolateLeft:"clamp",extrapolateRight:"clamp"});
  return <AbsoluteFill style={{pointerEvents:"none"}}>
    <div style={{position:"absolute",left:1090,top:905,width:extent,height:3,background:accent}}>
      <div style={{position:"absolute",right:-4,top:-4,width:11,height:11,borderRadius:"50%",background:accent}}/>
    </div>
    <div style={{position:"absolute",left:1090,top:927,overflow:"hidden",whiteSpace:"nowrap",width:extent,fontFamily:mono,fontSize:27,color:accent}}>ORDERED CORNERS</div>
  </AbsoluteFill>;
}
