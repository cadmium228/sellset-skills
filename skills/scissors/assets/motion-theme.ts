// motion-theme.ts — единый источник цветов, кривых и пружин для Remotion-проекта.
// Скопируй в src/theme.ts и подгони палитру под бренд. Не хардкодь цвета в компонентах.
import {Easing} from 'remotion';

export const theme = {
  colors: {
    bg: '#0A0A0F',
    bgAlt: '#12121A',
    primary: '#7C3AED', // hero-цвет: не больше одного элемента на кадр
    accent: '#22D3EE',
    text: '#F4F4F5',
    textDim: '#A1A1AA',
    glow: 'rgba(124, 58, 237, 0.4)',
  },
  fonts: {
    display: 'ScissorsManrope',
    body: 'ScissorsManrope',
    mono: 'monospace',
  },
  // Главные кривые. Линейная интерполяция запрещена, кроме равномерного вращения/скролла.
  ease: {
    out: Easing.bezier(0.16, 1, 0.3, 1), // easeOutExpo — входы
    inOut: Easing.bezier(0.83, 0, 0.17, 1), // easeInOutQuint — движения, Ken Burns
    in: Easing.bezier(0.7, 0, 0.84, 0), // только выходы
  },
  spring: {
    snappy: {damping: 14, stiffness: 160, mass: 0.6}, // UI, слова
    smooth: {damping: 20, stiffness: 90, mass: 1}, // большие элементы
    bouncy: {damping: 11, stiffness: 170, mass: 0.7}, // игривые акценты
  },
} as const;
