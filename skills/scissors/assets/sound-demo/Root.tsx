import {loadFont} from '@remotion/fonts';
import {AbsoluteFill, Composition, continueRender, delayRender, cancelRender, spring, staticFile, useCurrentFrame, useVideoConfig} from 'remotion';
import type {FC} from 'react';
import plan from './timing.json';
import {SoundLayer} from './SoundLayer';
import {theme} from './theme';

const c = theme.colors;
const {wood, metal, glass, settle} = plan.markers;
const beats = [wood, metal, glass, settle];
if (beats.some((f, i) => !Number.isInteger(f) || f <= (beats[i-1] ?? 0) || f >= plan.frames)) {
  throw Error('Check marker order and bounds in timing.json');
}
const wait = delayRender('Manrope');
loadFont({family: theme.fonts.display, url: staticFile('fonts/Manrope.ttf'), weight: '200 800'})
  .then(() => continueRender(wait)).catch(cancelRender);
const clamp = (n: number) => Math.max(0, Math.min(1, n));
const sizes = [245,640,1035,1100];
const labels = ['Wood','Metal','Glass'];
const floor = 445;
const radius = 36;

function flight(frame: number) {
  if (frame <= wood) {
    const t = clamp(frame / wood);
    return {x: 106 + (sizes[0]-106) * t, y: 194 + (floor - radius - 194) * t*t};
  }
  for (let i = 1; i < beats.length; i++) {
    if (frame <= beats[i]) {
      const t = (frame-beats[i-1]) / (beats[i]-beats[i-1]);
      const height = 195 * Math.pow((beats[i]-beats[i-1]) / (metal-wood), 2);
      return {x: sizes[i-1] + (sizes[i]-sizes[i-1]) * t, y: floor - radius - 4*height*t*(1-t)};
    }
  }
  return {x:sizes[3]+30*theme.ease.out(clamp((frame-settle)/(.48*plan.fps))),y:floor-radius};
}

const Paint = () => <defs>
  <radialGradient id="ball" cx="30%" cy="21%" r="80%">
    <stop stopColor={c.glow}/><stop offset=".36" stopColor={c.fire}/><stop offset=".86" stopColor={c.brick}/><stop offset="1" stopColor={c.dark}/>
  </radialGradient>
  <linearGradient id="oak" x2="0" y2="1"><stop stopColor={c.woodLight}/><stop offset=".12" stopColor={c.wood}/><stop offset="1" stopColor={c.woodEdge}/></linearGradient>
  <linearGradient id="steel"><stop stopColor={c.tinDark}/><stop offset=".035" stopColor={c.tin}/><stop offset=".15" stopColor={c.tinLight}/><stop offset=".46" stopColor={c.tin}/><stop offset=".64" stopColor={c.tinLine}/><stop offset=".91" stopColor={c.tinLight}/><stop offset="1" stopColor={c.tin}/></linearGradient>
  <linearGradient id="silica" x2=".9" y2=".24"><stop stopColor={c.glass}/><stop offset=".12" stopColor={c.frost}/><stop offset=".6" stopColor={c.mint}/><stop offset="1" stopColor={c.glass}/></linearGradient>
  <filter id="soft" x="-50%" y="-200%" width="200%" height="500%"><feGaussianBlur stdDeviation="7"/></filter>
  <clipPath id="plate"><rect x="-151" width="302" height="60" rx="14"/></clipPath>
</defs>;

const Slab: FC<{i:number; frame:number; fps:number}> = ({i, frame, fps}) => {
  const impact = i === 2 && frame >= settle ? settle : beats[i];
  const elapsed = (frame - impact) / fps;
  const kick = elapsed < 0 ? 0 : Math.sin(elapsed * 48) * Math.exp(-elapsed * 17) * (impact === settle ? 3 : 7);
  const enter = spring({frame:frame - i*4, fps, config:theme.spring, durationInFrames:Math.round(.39*fps)});
  const reveal = theme.ease.out(clamp((frame - beats[i])/(.24*fps)));
  const leave = theme.ease.in(clamp((frame - plan.frames + fps*.27 + (2-i)*3)/(fps*.25)));
  const rings = clamp(elapsed / .38);
  const outline = [c.woodEdge,c.tinDark,c.sea][i];
  return <g transform={`translate(${sizes[i]},${floor+kick+(1-enter)*28+leave*22})`} opacity={enter*(1-leave)}>
    <ellipse cx="5" cy="65" rx="145" ry="10" fill={c.dim} opacity=".29" filter="url(#soft)"/>
    <rect x="-151" y="4" width="302" height="60" rx="14" fill={outline}/>
    <g clipPath="url(#plate)">
      <rect x="-151" width="302" height="60" fill={`url(#${['oak','steel','silica'][i]})`}/>
      {i===0 && Array.from({length:11},(_,k)=><path key={k} transform={`translate(0,${k*5.8-8})`} d={`M-156 0 Q-90 ${Math.cos(k)*12} -45 0 T64 0 T156 2`} fill="none" stroke={c.woodEdge} strokeWidth={k%3?1:2} opacity=".46"/>)}
      {i===1 && Array.from({length:14},(_,k)=><path key={k} d={`M-152 ${k*4+2} h306`} stroke={c.tinDark} strokeWidth=".7" opacity=".25"/>)}
      {i===2 && <><path d="M-101 -6l-42 78h30l42-78ZM-62 -6l-42 78h9l42-78ZM98 -6 56 72h45l42-78Z" fill={c.white} opacity=".55"/><path d="M-146 50h292M-144 53h290" stroke={c.sea} opacity=".5"/></>}
      <path d="M-145 6h290" stroke={c.white} strokeWidth="3" opacity=".75"/>
    </g>
    {elapsed >= 0 && rings < 1 && <g transform={`translate(${impact===settle?sizes[3]-sizes[2]:0},0)`} opacity={1-rings}>
      {[-1,1].map(side=><path key={side} d={`M${side*(36+rings*42)} ${-12-18*rings}l${side*(14+10*rings)} -14`} stroke={outline} strokeLinecap="round" strokeWidth="4"/>)}
    </g>}
    <text textAnchor="middle" y={128+14*(1-reveal)} fontSize="35" letterSpacing="-1.3" fontWeight="730" opacity={reveal} fill={c.ink}>{labels[i]}</text>
  </g>;
};

const Study: FC = () => {
  const frame = useCurrentFrame();
  const {fps, durationInFrames} = useVideoConfig();
  const {x,y} = flight(frame);
  const last = theme.ease.in(clamp((frame-durationInFrames+.31*fps)/(.24*fps)));
  const head = theme.ease.out(clamp(frame/(fps*.32)));
  const squash = Math.max(...beats.map(n=>Math.max(0, 1-Math.abs(frame-n)/(.048*fps))));
  const near = clamp(1-(floor-radius-y)/215);
  const grain = `url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='156' height='156'%3E%3Cfilter id='n'%3E%3CfeTurbulence type='fractalNoise' baseFrequency='.75' numOctaves='2'/%3E%3C/filter%3E%3Crect width='156' height='156' filter='url(%23n)'/%3E%3C/svg%3E")`;
  return <AbsoluteFill style={{background:`radial-gradient(ellipse at ${46+Math.sin(frame/fps)*4}% 38%, ${c.white},${c.sand} 75%,${c.shade})`}}>
    <svg viewBox="0 0 1280 720" width="100%" height="100%" style={{fontFamily:theme.fonts.display}}>
      <Paint/>
      <g fill={c.ink} opacity={head*(1-last)} transform={`translate(0,${(1-head)*15-last*22})`}>
        <text x="640" y="121" textAnchor="middle" fontSize="64" fontWeight="800" letterSpacing="-3.2">What does each material sound like?</text>
      </g>
      {labels.map((name,i)=><Slab key={name} i={i} frame={frame} fps={fps}/>)}
      <g opacity={1-last}>
        <ellipse cx={x} cy={floor+1} rx={57-near*21} ry="6" fill={c.ink} opacity={near*.32} filter="url(#soft)"/>
        <g transform={`translate(${x},${y+squash*4}) scale(${1+squash*.106},${1-squash*4/radius})`}>
          <circle r={radius} fill="url(#ball)"/>
          <ellipse cx="-13" cy="-19" rx="8" ry="4" transform="rotate(-28 -13 -19)" fill={c.white} opacity=".72"/>
        </g>
      </g>
    </svg>
    <AbsoluteFill style={{backgroundColor:c.woodLight,mixBlendMode:'soft-light',opacity:.12}}/>
    <AbsoluteFill style={{backgroundImage:grain,opacity:.065,mixBlendMode:'multiply'}}/>
    <AbsoluteFill style={{boxShadow:`inset 0 0 90px ${c.dim}18`}}/>
    <SoundLayer markers={plan.markers}/>
  </AbsoluteFill>;
};

export const Root: FC = () => <Composition id="Materials" component={Study} fps={plan.fps}
  width={plan.width} height={plan.height} durationInFrames={plan.frames}/>;
