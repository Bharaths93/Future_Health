import type { Config } from 'tailwindcss';
import tokens from '../../packages/shared/design-tokens/tokens.json';

const config: Config = {
  darkMode: 'class',
  content: [
    './pages/**/*.{js,ts,jsx,tsx,mdx}',
    './components/**/*.{js,ts,jsx,tsx,mdx}',
    './app/**/*.{js,ts,jsx,tsx,mdx}',
  ],
  theme: {
    extend: {
      colors: {
        nightInk: tokens.color.nightInk,
        deepDusk: tokens.color.deepDusk,
        ember: tokens.color.ember,
        dawnRose: tokens.color.dawnRose,
        seaGlass: tokens.color.seaGlass,
        sand: tokens.color.sand,
        urgentCare: tokens.color.urgentCare,
        dimEmber: tokens.color.dimEmber,
        mutedDusk: tokens.color.mutedDusk,
        surface: tokens.color.surface,
        onDark: tokens.color.text.onDark,
        onDarkMuted: tokens.color.text.onDarkMuted,
        onLight: tokens.color.text.onLight,
        onLightMuted: tokens.color.text.onLightMuted,
        state: tokens.color.state,
      },
      fontFamily: {
        'arabic-ui': ['IBM Plex Sans Arabic', 'sans-serif'],
        'arabic-display': ['Reem Kufi', 'sans-serif'],
        'latin-ui': ['Inter', 'sans-serif'],
        'latin-display': ['Instrument Serif', 'serif'],
      },
      borderRadius: {
        sm: tokens.radius.sm,
        md: tokens.radius.md,
        lg: tokens.radius.lg,
        xl: tokens.radius.xl,
        full: tokens.radius.full,
      },
      boxShadow: {
        'glow-sm': tokens.elevation.glow.sm + ' rgba(242, 161, 84, 0.2)',
        'glow-md': tokens.elevation.glow.md + ' rgba(242, 161, 84, 0.35)',
        'glow-lg': tokens.elevation.glow.lg + ' rgba(242, 161, 84, 0.5)',
        'glow-seaglass': '0 0 32px rgba(127, 200, 181, 0.4)',
        'glow-rose': '0 0 32px rgba(233, 130, 111, 0.4)',
      },
      animation: {
        'ember-breathe': 'emberBreathe 4s ease-in-out infinite',
        'ember-pulse-slow': 'emberPulseSlow 6s ease-in-out infinite',
        'ember-shimmer': 'emberShimmer 3s ease-in-out infinite',
      },
      keyframes: {
        emberBreathe: {
          '0%, 100%': { transform: 'scale(1)', opacity: '0.9' },
          '50%': { transform: 'scale(1.06)', opacity: '1' },
        },
        emberPulseSlow: {
          '0%, 100%': { transform: 'scale(0.98)', opacity: '0.4' },
          '50%': { transform: 'scale(1.02)', opacity: '0.6' },
        },
        emberShimmer: {
          '0%, 100%': { filter: 'brightness(1)' },
          '50%': { filter: 'brightness(1.18)' },
        },
      },
    },
  },
  plugins: [],
};
export default config;
