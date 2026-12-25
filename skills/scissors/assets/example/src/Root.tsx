import {loadFont} from '@remotion/fonts';
import {AbsoluteFill, Composition, Easing, Img, cancelRender, continueRender, delayRender, interpolate, staticFile, useCurrentFrame, useVideoConfig} from 'remotion';
import {useLayoutEffect, useRef, useState, type FC} from 'react';
import plan from './timing.json';
import track from './tracks.json';

const keys = ['top', 'middle', 'bottom'] as const;
type Label = (typeof keys)[number];
type Props = Record<Label, string>;
const paint = {field: '#EBD7A3', light: '#F0DEB3', ink: '#29251F', edge: 'rgba(54,39,25,.075)'};
const family = 'SoilManrope';
const arrive = Easing.bezier(0.22, 0.85, 0.28, 1);
const fontReady = loadFont({family, url: staticFile('fonts/Manrope.ttf'), weight: '200 800'});

function plateAt(frame: number) {
  const {first, last, holdLast} = plan.plate;
  const n = holdLast ? Math.min(first + frame, last) : first + frame;
  const row = track.frames[n - track.first];
  if (!row || track.fps !== plan.fps || track.width !== plan.width || track.height !== plan.height) {
    throw new Error('The rendered plate and camera data need matching frames, FPS and dimensions.');
  }
  return {n, row};
}

const Plate: FC = () => {
  const {n} = plateAt(useCurrentFrame());
  return <Img name="Soil cross section" src={staticFile(`plate/soil_${String(n).padStart(4,'0')}.png`)}
    style={{width:'100%',height:'100%',objectFit:'contain'}} />;
};

const Names: FC<Props> = (text) => {
  const frame = useCurrentFrame();
  const {width, height} = useVideoConfig();
  const {row} = plateAt(frame);
  const layer = useRef<HTMLDivElement>(null);
  const [wait] = useState(() => delayRender('Measure Cyrillic labels'));
  const fontSize = Math.round(height * 0.068);
  const [fadeFrom, fadeTo] = plan.questionExit;
  const leave = interpolate(frame,[fadeFrom,fadeTo],[0,1],{easing:Easing.bezier(.4,0,.55,1),extrapolateLeft:'clamp',extrapolateRight:'clamp'});
  useLayoutEffect(() => {
    let active = true;
    fontReady.then(() => {
      if (!active || !layer.current) return;
      const labels = layer.current.querySelectorAll<HTMLElement>('[data-caption]');
      let bottom = 0;
      for (const node of Array.from(labels)) {
        const x = node.offsetLeft, y = node.offsetTop;
        if (node.scrollWidth > node.clientWidth+1 || x < width * plan.safe || y < height * plan.safe ||
            y+node.offsetHeight > height*(1-plan.safe) || y < bottom) {
          throw new Error(`Unsafe or overlapping label: ${node.dataset.caption}. Shorten the text or recompose.`);
        }
        bottom = y + node.offsetHeight;
      }
      continueRender(wait);
    }).catch(cancelRender);
    return () => {active = false;};
  },[frame,width,height,wait,text.top,text.middle,text.bottom]);
  const column = width*(row.middle.x+.046);
  return <AbsoluteFill ref={layer} style={{fontFamily:family,color:paint.ink,fontWeight:790,letterSpacing:'-0.04em'}}>
    {frame < fadeTo ? <div data-caption="question" style={{position:'absolute',left:column,top:height*.39,width:width*(1-plan.safe)-column,
      fontSize:height*.093,letterSpacing:'-0.046em',lineHeight:1.04,whiteSpace:'nowrap',opacity:1-leave,
      translate:`0 ${-leave*height*.038}px`,clipPath:`inset(0 0 ${leave*100}% 0)`}}>Under the<br/>grass?</div> : null}
    {keys.map((id, i) => {
      const point = row[id];
      const from = plan.labels[i];
      if (!point.inFrame || frame < from) return null;
      const p = interpolate(frame, [from, from + plan.revealFrames], [0, 1], {
        easing: arrive, extrapolateLeft:'clamp', extrapolateRight:'clamp',
      });
      const x = width * (point.x + .046);
      const y = height * point.y;
      const line = Math.ceil(fontSize * 1.28);
      return <div key={id} data-caption={id} style={{position:'absolute',left:x,top:y-line/2,overflow:'hidden',height:line,
        width:width*(1-plan.safe)-x,clipPath:`inset(0 ${(1-p)*100}% 0 0)`}}>
        <div style={{letterSpacing:'-0.04em',whiteSpace:'nowrap',fontSize,lineHeight:`${line}px`,width:'max-content',
          translate:`0 ${(1-p)*line*.54}px`,opacity:Math.min(1, p*1.7)}}>{text[id]}</div>
      </div>;
    })}
  </AbsoluteFill>;
};

const Soil: FC<Props> = (props) => <AbsoluteFill style={{background:`radial-gradient(ellipse at 42% 38%,${paint.light},${paint.field} 74%)`}}>
  <Plate />
  <Names {...props} />
  <AbsoluteFill style={{boxShadow:`inset 0 0 250px ${paint.edge}`,pointerEvents:'none'}} />
</AbsoluteFill>;

export const Root: FC = () => <Composition id="Soil" component={Soil} width={plan.width} height={plan.height}
  fps={plan.fps} durationInFrames={plan.frames} defaultProps={{top:'Turf',middle:'Soil',bottom:'Rock'}} />;
