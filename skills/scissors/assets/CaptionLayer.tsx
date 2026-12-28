import type {Caption} from '@remotion/captions';
import {Interactive, useCurrentFrame, useVideoConfig} from 'remotion';

type Page = Caption & {tokens?: Caption[]; bottomPx?: number};
type Layout = {
  width: number;
  height: number;
  leftPx: number;
  rightPx: number;
  maxHeightPx: number;
};
type Track = {
  pages: Page[];
  frames?: number;
  fps?: number;
  layout?: Layout;
  markers?: Record<string, number>;
};

function activePage(pages: Page[], ms: number) {
  let left = 0, right = pages.length;
  while (left < right) {
    const mid = Math.floor((left + right) / 2);
    if (pages[mid].endMs <= ms) left = mid + 1;
    else right = mid;
  }
  const page = pages[left];
  return page && page.startMs <= ms ? page : null;
}

// Mount once at composition time zero. Keep caption text still during inter-word pauses.
export function CaptionLayer({track, markers, highlight = false, accent = '#89F9D1'}: {
  track: Track;
  markers?: Record<string, number>;
  highlight?: boolean;
  accent?: string;
}) {
  const {fps, width, height, durationInFrames} = useVideoConfig();
  const ms = useCurrentFrame() * 1000 / fps;
  const {layout} = track;
  if ((track.fps !== undefined && Math.abs(track.fps - fps) > 0.000001) ||
      (track.frames !== undefined && track.frames !== durationInFrames) ||
      (layout && (layout.width !== width || layout.height !== height)) ||
      Object.entries(track.markers ?? {}).some(([name, frame]) => markers?.[name] !== frame)) {
    throw new Error('Check caption dimensions, timing and markers={timing.markers}. Rebuild with speech_timing.py.');
  }
  const page = activePage(track.pages, ms);
  if (!page) return null;
  if (layout && page.bottomPx === undefined) {
    throw new Error('Missing caption placement. Rebuild the track with --regions.');
  }
  const tokens = highlight ? page.tokens : undefined;
  return <Interactive.Div name="Speech captions" style={{
    position: 'absolute', bottom: page.bottomPx ?? '16%',
    left: layout?.leftPx ?? '6%', right: layout?.rightPx ?? '6%',
    textAlign: 'center', whiteSpace: 'pre-wrap', color: '#fff',
    fontFamily: 'Manrope, sans-serif', fontWeight: 700,
    fontSize: Math.min(width, height) * 0.043, lineHeight: 1.24,
  }}>
    <div ref={box => {
      if (layout && box && (box.offsetHeight > layout.maxHeightPx || box.scrollWidth > box.clientWidth)) {
        throw new Error(`Caption at ${page.startMs} ms exceeds its band. Reflow the text or reserve more lines.`);
      }
    }} style={{
      display: 'inline-block', backgroundColor: 'rgba(10, 14, 20, 0.88)',
      verticalAlign: layout ? 'bottom' : undefined,
      padding: '0.2em 0.44em', borderRadius: '0.25em', maxWidth: '100%',
      boxSizing: 'border-box', overflowWrap: 'anywhere',
    }}>
      {tokens?.length ? tokens.map((word, i) =>
        <span key={i} style={{color: word.startMs <= ms && ms < word.endMs ? accent : 'inherit'}}>
          {word.text}
        </span>
      ) : page.text}
    </div>
  </Interactive.Div>;
}
