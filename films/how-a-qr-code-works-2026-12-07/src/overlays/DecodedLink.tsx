import React from "react";
import {spring,useCurrentFrame} from "remotion";
import {accent,mono} from "../kit/tokens";
export function DecodedLink() {
  const reveal=spring({frame:useCurrentFrame(),fps:30,config:{damping:30,stiffness:135}});
  return <section style={{position:"absolute",left:1034,top:702,color:accent,fontFamily:mono}}>
    <div style={{width:512,height:3,background:accent,transformOrigin:"left",transform:`scaleX(${reveal})`}} />
    <div style={{fontSize:29,marginTop:29,opacity:reveal,transform:`translateY(${12*(1-reveal)}px)`}}>RECOVERED MESSAGE</div>
  </section>;
}
