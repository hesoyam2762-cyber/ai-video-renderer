import React from "react";
import {useCurrentFrame, spring} from "remotion";
import {accent, mono} from "../kit/tokens";
export function CameraInput() {
  const approach = spring({frame:useCurrentFrame(),fps:30,config:{damping:25,stiffness:88}});
  const size=520+94*approach;
  return <div style={{position:"absolute",left:516-size/2,top:551-size/2,width:size,height:size,borderRadius:"50%",boxShadow:`inset 0 0 0 3px ${accent}`,opacity:approach}}>
    <span style={{position:"absolute",bottom:-48,right:-50,font:"27px "+mono,color:accent}}>CAMERA SAMPLE</span>
  </div>;
}
