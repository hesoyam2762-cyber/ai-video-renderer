import React from "react";
import { AbsoluteFill, Easing, interpolate, useCurrentFrame } from "remotion";
import { accent, frameLine, heading, ink, mono, paper } from "../kit/tokens";

const headings = ["Map the grid","Read a row","Find a dark cell","Sample a bit","Group the bits","Read the message","Carry extra bits","Recover missing data","Test a missing patch"];
const roles = ["MODULE CENTERS","READ HEAD","LIGHT LEVEL","BIT VALUE","DATA BLOCK","PAYLOAD","ERROR CORRECTION","RECOVERY","OCCLUSION"];
export function Sampling({phase, matrix, movement}: {phase:number; matrix:number[][]; movement:number}) {
  const frame = useCurrentFrame();
  const ease = interpolate(frame,[0,20],[0,1],{easing:Easing.out(Easing.cubic),extrapolateRight:"clamp"});
  const row = 10 + phase;
  const col = 11 + phase;
  const area = 708;
  const unit = area / matrix.length;
  const focusX = col * unit;
  const focusY = row * unit;
  return <AbsoluteFill style={{background:"radial-gradient(ellipse at 30% 14%,#fdfaf2,#c7bca9)",color:ink,fontFamily:heading}}>
    <svg width="1920" height="1080" style={{position:"absolute"}}>
      <defs><filter id="grain-final"><feTurbulence baseFrequency=".75" numOctaves="2" seed="41"/></filter></defs>
      <rect width="1920" height="1080" opacity=".025" filter="url(#grain-final)"/>
      <path d="M96 143H1824 M96 930H1824" stroke={frameLine} strokeWidth="2"/>
      <path d={`M770 ${200 + focusY * .75} C942 ${240+focusY}, 882 518, 1000 518`} stroke={accent} fill="none" strokeWidth="3" opacity={ease}/>
    </svg>
    <div style={{position:"absolute",left:96,top:82,fontFamily:mono,fontSize:28,letterSpacing:4}}>SYMBOL / MODULE SAMPLING</div>
    <svg width={area} height={area} viewBox={`0 0 ${area} ${area}`} style={{position:"absolute",left:112,top:181,background:paper,borderRadius:20,boxShadow:"0 2px 6px #201d1830,0 20px 60px #201d1850",transform:`perspective(1600px) rotateY(${(phase<2?-8:phase>6?8:0) * ease}deg) translate(${(phase%2 ? -1 : 1) * (movement*42-21)}px, ${(phase%3-1) * (movement*28-14)}px) scale(${1+movement*.055})`}}>
      {matrix.flatMap((line,y)=>line.map((value,x)=>value ? <rect key={y*matrix.length+x} x={x*unit} y={y*unit} width={unit+.15} height={unit+.15} fill={ink}/> : null))}
      {phase<4 && <path d={`M0 ${focusY+unit/2}H${area}`} stroke={accent} strokeWidth="3" opacity={ease}/>}
      {phase>=4 && phase<=7 && <path d={`M${focusX} ${focusY}h${unit*4}v${unit*3}h${-unit*4}Z`} fill="#aeb6ff80" stroke={accent} strokeWidth="3"/>}
      {phase===8 && <rect x={focusX-unit*3} y={focusY-unit*4} width={unit*6} height={unit*6} fill={paper} stroke={accent} strokeWidth={3} opacity={ease}/>}
      <circle cx={focusX+unit/2} cy={focusY+unit/2} r={phase===3?10:5} fill={accent} opacity={ease}/>
    </svg>
    <div style={{position:"absolute",left:1005,top:311,width:790}}>
      <div style={{color:accent,fontFamily:mono,fontSize:30,letterSpacing:3}}>{roles[phase]}</div>
      <div style={{fontWeight:750,fontSize:106,letterSpacing:-5,lineHeight:.97,marginTop:26}}>{headings[phase]}</div>
      {phase===3 && <div style={{fontFamily:mono,fontSize:54,marginTop:32}}>{matrix[row][col] ? "DARK → 1" : "LIGHT → 0"}</div>}
      {phase===5 && <div style={{fontFamily:mono,fontSize:38,marginTop:32}}>https://example.org/qr</div>}
    </div>
  </AbsoluteFill>;
}
