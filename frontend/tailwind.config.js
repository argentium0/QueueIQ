/** @type {import('tailwindcss').Config} */
export default {
  content: ['./index.html', './src/**/*.{js,ts,jsx,tsx}'],
  theme: {
    extend: {
      transitionTimingFunction: {
        editorial: 'var(--ease-editorial)',
      },
      keyframes: {
        reveal: {
          from: { opacity: '0', transform: 'translateY(14px) scale(0.985)' },
          to: { opacity: '1', transform: 'translateY(0) scale(1)' },
        },
        'token-in': {
          from: { opacity: '0', transform: 'translateY(4px) scale(0.965)' },
          to: { opacity: '1', transform: 'translateY(0) scale(1)' },
        },
        'scale-in': {
          from: { opacity: '0', transform: 'scale(0.95)' },
          to: { opacity: '1', transform: 'scale(1)' },
        },
        'check-in': {
          from: { opacity: '0', transform: 'scale(0.72)' },
          to: { opacity: '1', transform: 'scale(1)' },
        },
      },
      animation: {
        reveal: 'reveal 480ms var(--ease-editorial) backwards',
        'token-in': 'token-in 380ms var(--ease-editorial) backwards',
        'scale-in': 'scale-in 280ms var(--ease-editorial) backwards',
        'check-in': 'check-in 220ms var(--ease-editorial) backwards',
      },
      fontFamily: {
        sans: ['"Hanken Grotesk"', 'system-ui', 'sans-serif'],
        display: ['Fraunces', 'Georgia', 'serif'],
        mono: ['"IBM Plex Mono"', 'ui-monospace', 'monospace'],
      },
      colors: {
        primary: 'rgb(var(--color-primary) / <alpha-value>)',
        secondary: 'rgb(var(--color-secondary) / <alpha-value>)',
        accent: 'rgb(var(--color-accent) / <alpha-value>)',
        canvas: 'rgb(var(--color-canvas) / <alpha-value>)',
        surface: 'rgb(var(--color-surface) / <alpha-value>)',
        ink: 'rgb(var(--color-ink) / <alpha-value>)',
        muted: 'rgb(var(--color-muted) / <alpha-value>)',
        line: 'rgb(var(--color-secondary) / 0.12)',
      },
    },
  },
  plugins: [],
};
