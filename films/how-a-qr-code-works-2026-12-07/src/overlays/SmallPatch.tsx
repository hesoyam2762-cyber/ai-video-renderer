import React from "react";
import {Easing,interpolate,useCurrentFrame} from "remotion";
import {accent,mono} from "../kit/tokens";
export function SmallPatch() {
  const frame=useCurrentFrame();
  const radius=interpolate(frame,[0,100],[37,81],{easing:Easing.inOut(Easing.cubic),extrapolateRight:"clamp"});
  return <aside style={{position:"absolute",left:511-radius,top:539-radius,transform:`translateY(${frame*.13}px)`}}>
    <svg width={radius*2} height={radius*2} style={{overflow:"visible"}}>
      <ellipse cx={radius} cy={radius} rx={radius} ry={radius*.76} fill="none" stroke={accent} strokeWidth={3}/>
      <path d={`M${radius*1.6} ${radius*1.6}l81 71h89`} stroke={accent} fill="none" strokeWidth={2}/>
    </svg>
    <span style={{display:"block",marginLeft:radius*2+131,marginTop:22,color:accent,fontFamily:mono,fontSize:27}}>TEST AREA</span>
  </aside>;
}
