import React from "react";
import { AbsoluteFill, Composition, registerRoot } from "remotion";

const ink = "#14110f";
const paper = "#f4f0e8";
const accent = "#2a3be0";
const labels = ["How a QR code works", "Find the corners", "Camera view", "Anatomy of a symbol", "Error correction", "From image to message"];

function StyleFrame({ variant = 0 }: { variant?: number }) {
  const x = variant % 2 ? 170 : 880;
  const titleX = variant % 2 ? 1000 : 96;
  const size = 605;
  return (
    <AbsoluteFill style={{ color: ink, background: "radial-gradient(ellipse at 29% 15%, #fcfaf4, #d8d1c3)", fontFamily: "Arial, sans-serif" }}>
      <svg width="1920" height="1080" style={{ position: "absolute" }} aria-hidden>
        <defs><filter id="paper-grain"><feTurbulence baseFrequency=".8" numOctaves="2" seed="12" /></filter></defs>
        <rect width="1920" height="1080" opacity=".025" filter="url(#paper-grain)" />
        <path d="M96 167H1824 M96 908H1824" stroke="#847f75" strokeWidth="1.5" />
      </svg>
      <div style={{ position: "absolute", left: 96, top: 105, fontFamily: "monospace", fontSize: 28, letterSpacing: 4 }}>FIELD NOTES / QR</div>
      <div style={{ position: "absolute", left: titleX, top: 365, width: 730, fontWeight: 750, fontSize: 102, letterSpacing: -4, lineHeight: 1 }}>{labels[variant]}</div>
      <div style={{ position: "absolute", left: x, top: 236, width: 790, height: 610, background: "linear-gradient(145deg,#fffefa,#ebe5d7)", borderRadius: 20, boxShadow: "0 1px 2px #14110f15,0 8px 24px #14110f20,0 34px 72px #14110f24" }}>
        <svg width="790" height="610" viewBox="0 0 790 610">
          <g transform={`translate(${variant === 4 ? 170 : 174} 83) scale(.71)`}>
            <rect width={size} height={size} fill={paper} rx="10" />
            {[0, 1, 2].map((n) => <g key={n} transform={`translate(${n === 1 ? 440 : 58} ${n === 2 ? 440 : 58})`}><rect width="112" height="112" fill={ink}/><rect x="17" y="17" width="78" height="78" fill={paper}/><rect x="34" y="34" width="44" height="44" fill={ink}/></g>)}
            {Array.from({ length: 225 }, (_, k) => {
              const col = k % 15, row = Math.floor(k / 15);
              if ((row < 4 && (col < 4 || col > 10)) || (row > 10 && col < 4) || (k * 17 + row * 11) % 9 < 5) return null;
              return <rect key={k} x={57 + col * 34} y={57 + row * 34} width="21" height="21" fill={ink} opacity={variant === 4 && row > 7 ? .3 : .94} />;
            })}
            <path d={variant === 4 ? "M300 290V470H542V290Z" : "M43 198V44H195 M426 44H565V190 M43 425V565H195"} fill="none" stroke={accent} strokeWidth="4" strokeLinecap="round" />
          </g>
          <path d="M575 430C640 430 660 462 699 462" stroke={accent} strokeWidth="2" fill="none" />
          <circle cx="699" cy="462" r="5" fill={accent} />
        </svg>
      </div>
    </AbsoluteFill>
  );
}

registerRoot(() => <>{labels.map((_,variant) => <Composition key={variant} id={`Style${variant}`} component={StyleFrame} defaultProps={{variant}} durationInFrames={1} width={1920} height={1080} fps={30}/>)}</>);
