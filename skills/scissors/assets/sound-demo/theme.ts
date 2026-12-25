import {Easing} from 'remotion';

export const theme = {
  colors: {
    sand: '#eee6d1', white: '#fffbee', shade: '#e1d2b2', ink: '#272820', dim: '#7d735e',
    fire: '#ff6437', glow: '#ffb383', brick: '#ae270f', dark: '#671c17',
    wood: '#dc9259', woodLight: '#ffce86', woodEdge: '#884423', woodLine: '#ae6038',
    tin: '#9aacb2', tinLight: '#fbffff', tinDark: '#40545f', tinLine: '#677e89',
    glass: '#77bbb0', frost: '#d5fff0', sea: '#276f69', mint: '#a0e1d0',
  },
  fonts: {display: 'SoundManrope'},
  ease: {out: Easing.bezier(.20, .79, .18, 1), in: Easing.bezier(.6, 0, .8, .41)},
  spring: {damping: 19, stiffness: 200, mass: .75},
} as const;
