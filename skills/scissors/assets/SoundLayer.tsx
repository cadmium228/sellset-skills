import {Audio} from '@remotion/media';
import {staticFile, useVideoConfig} from 'remotion';
import track from './sound-studio.json';

// Mount once at the root. The single WAV already includes pre-roll and all cues.
export function SoundLayer({markers = {}}: {markers?: Record<string, number>}) {
  const {fps, durationInFrames} = useVideoConfig();
  const changed = Object.entries(track.markers).filter(([name, frame]) => markers[name] !== frame);
  if (changed.length || Math.abs(fps - track.fps) > 0.000001 || durationInFrames !== track.frames) {
    const names = changed.map(([name]) => name).join(', ') || 'fps / frames';
    throw new Error(`Звук устарел (${names}). Выполните scissors/scripts/sync.py для проекта.`);
  }
  return <Audio src={staticFile(track.src)} />;
}
