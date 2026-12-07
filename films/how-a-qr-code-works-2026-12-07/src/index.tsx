import React from "react";
import { AbsoluteFill, Composition, Easing, Img, OffthreadVideo, Sequence, interpolate, registerRoot, staticFile, useCurrentFrame } from "remotion";
import timeline from "../work/how-a-qr-code-works-2026-12-07/timeline.json";
import matrix from "./matrix.json";
import { Sampling } from "./scenes/Sampling";
import { CameraInput } from "./overlays/CameraInput";
import { Finders } from "./overlays/Finders";
import { Orientation } from "./overlays/Orientation";
import { Perspective } from "./overlays/Perspective";
import { SmallPatch } from "./overlays/SmallPatch";
import { MissingFinder } from "./overlays/MissingFinder";
import { DecodedLink } from "./overlays/DecodedLink";

const overlayByMedia: Record<string, React.FC> = {
  scan:CameraInput, locate:Finders, orientation:Orientation, guide:Perspective,
  cover:SmallPatch, blocked:MissingFinder, result:DecodedLink,
};
type Shot = typeof timeline.shots[number];

function ShotView({shot,phase}: {shot:Shot;phase:number}) {
  const frame = useCurrentFrame();
  const duration = Math.round((shot.end-shot.start)*30);
  const fraction = Math.min(1,frame/Math.max(1,duration-1));
  const move = interpolate(fraction,[0,1],[0,1],{easing:Easing.inOut(Easing.cubic)});
  const reveal = interpolate(frame,[0,7],[0,1],{extrapolateRight:"clamp",easing:Easing.out(Easing.cubic)});
  const style:React.CSSProperties = {};
  if (shot.transition_in === "aperture") style.clipPath = `ellipse(${35 + 65*reveal}% ${30 + 70*reveal}% at 50% 50%)`;
  if (shot.transition_in === "slide") style.transform = `translateX(${-82*(1-reveal)}px)`;
  if (shot.transition_in === "focus") style.filter = `blur(${3*(1-reveal)}px)`;
  if (shot.transition_in === "ink") style.opacity = .68+.32*reveal;
  if (shot.transition_in === "split") style.clipPath = `inset(${12*(1-reveal)}% 0)`;
  if (shot.transition_in === "wipe") style.clipPath = `inset(0 ${18*(1-reveal)}% 0 0)`;
  if (shot.transition_in === "lift") style.transform = `translateY(${38*(1-reveal)}px)`;
  if (shot.transition_in === "shutter") style.clipPath = `inset(${17*(1-reveal)}% 0 0 0)`;
  if (shot.base==="explainer") return <AbsoluteFill style={style}><Sampling phase={phase} matrix={matrix} movement={move}/></AbsoluteFill>;
  const name = shot.media_name!;
  const Overlay = overlayByMedia[name];
  const transform=name==="orientation"?`scale(${1+.025*move})`:name==="guide"?`scale(1.02) translateX(${-12+24*move}px)`:`scale(1.02) translateY(${10-20*move}px)`;
  return <AbsoluteFill style={style}>
    {shot.base==="video" ? <OffthreadVideo muted src={staticFile(`assets/video/${name}.mp4`)}/>
      : <Img src={staticFile(`assets/images/${name}.png`)} style={{width:1920,height:1080,transform}}/>}
    <Overlay/>
  </AbsoluteFill>;
}
function Film() {
  let phase=0;
  return <AbsoluteFill style={{background:"#eee7db"}}>
    {timeline.shots.map((shot)=>{
      const start=Math.round(shot.start*30);
      const end=Math.round(shot.end*30);
      const shotPhase=shot.base==="explainer"?phase++:0;
      return <Sequence key={shot.id} from={start} durationInFrames={end-start}>
        <ShotView shot={shot} phase={shotPhase}/>
      </Sequence>;
    })}
  </AbsoluteFill>;
}
registerRoot(()=><Composition id="QRCodeExplainer" component={Film} width={1920} height={1080} fps={30} durationInFrames={1272}/>);
