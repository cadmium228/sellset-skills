// 2D camera in composition pixels. Apply the returned matrix to a full-frame layer with origin 0 0.
export type Point = {x: number; y: number};
export type Zoom = {start: number; end: number; from: number; to: number; anchor: Point};
export type CameraSample = {s: number; tx: number; ty: number};

export function zoomAt(frame: number, shot: Zoom): CameraSample {
  const {start, end, from, to, anchor} = shot;
  if (![start, end, from, to, frame, anchor.x, anchor.y].every(Number.isFinite) || end <= start || Math.min(from, to) <= 0) {
    throw new Error('Expected a positive zoom, finite coordinates and an increasing frame range.');
  }
  const t = Math.min(1, Math.max(0, (frame - start) / (end - start)));
  const eased = t * t * t * (10 + t * (6 * t - 15));
  const s = from * Math.pow(to / from, eased);
  return {s, tx: (1 - s) * anchor.x, ty: (1 - s) * anchor.y};
}

export function matrixForCamera({s, tx, ty}: CameraSample) {
  return `matrix(${s},0,0,${s},${tx},${ty})`;
}

// Use samples for the moving interval alone, without unrelated holds, cuts or camera pans.
export function inspectZoom(samples: readonly CameraSample[], anchor: Point, fps: number, tolerance = 1.5) {
  if (samples.length < 5 || !Number.isFinite(fps) || fps <= 0 || ![anchor.x,anchor.y,tolerance].every(Number.isFinite) || tolerance < 0) {
    throw new Error('Need at least five samples, a valid anchor, a positive FPS and a non-negative tolerance.');
  }
  const problems: string[] = [];
  const speeds: number[] = [];
  let drift = 0;
  for (let i = 0; i < samples.length; i++) {
    const {s, tx, ty} = samples[i];
    if (![s,tx,ty].every(Number.isFinite) || s <= 0) throw new Error(`Invalid camera sample ${i}`);
    drift = Math.max(drift, Math.hypot((s-1)*anchor.x+tx, (s-1)*anchor.y+ty));
    if (i) speeds.push(Math.log(s / samples[i-1].s) * fps);
  }
  const delta = Math.log(samples[samples.length-1].s / samples[0].s);
  const peak = Math.max(...speeds.map(Math.abs));
  const mean = Math.abs(delta) * fps / speeds.length;
  const edge = Math.max(Math.abs(speeds[0]),Math.abs(speeds[speeds.length-1]));
  const jump = Math.max(...speeds.slice(1).map((v,i) => Math.abs(v-speeds[i])));
  if (drift > tolerance) problems.push('anchor drift');
  if (Math.abs(delta) < 1e-5) problems.push('no net zoom');
  if (speeds.some(v => v * Math.sign(delta) < -1e-4)) problems.push('direction change');
  if (peak && (peak < mean*1.15 || edge > peak*.4)) problems.push('linear or abrupt start/end');
  if (peak && (jump > peak*.46 || peak > 2.25)) problems.push('abrupt speed change or excessive speed');
  return {drift, peakLogSpeed: peak, problems};
}
