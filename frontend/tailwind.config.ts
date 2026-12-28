import type { Config } from 'tailwindcss'

export default {
  content: ['./index.html', './src/**/*.{vue,js,ts,jsx,tsx}'],
  theme: {
    extend: {
      fontSize: {
        xs: ['1.0625rem', { lineHeight: '1.55' }],
        sm: ['1.1875rem', { lineHeight: '1.6' }],
        base: ['1.25rem', { lineHeight: '1.6' }],
        lg: ['1.375rem', { lineHeight: '1.45' }],
        xl: ['1.5rem', { lineHeight: '1.35' }],
        '2xl': ['1.75rem', { lineHeight: '1.3' }],
        '3xl': ['2rem', { lineHeight: '1.25' }],
        '4xl': ['2.5rem', { lineHeight: '1.15' }],
      },
      colors: {
        brand: {
          50: '#eef8f5',
          100: '#d6efe8',
          200: '#aee0d2',
          300: '#7dcbb7',
          400: '#4bad97',
          500: '#2f917d',
          600: '#237462',
          700: '#1e5d50',
          800: '#1b4b42',
          900: '#183f38',
        },
        ink: {
          50: '#f6f7f9',
          100: '#eceef2',
          200: '#d5dae3',
          300: '#b2bbc9',
          400: '#8995a8',
          500: '#6b788d',
          600: '#566175',
          700: '#464f60',
          800: '#3c4351',
          900: '#353a45',
          950: '#22262e',
        },
      },
      fontFamily: {
        sans: [
          'Inter',
          'MiSans',
          'PingFang SC',
          'Microsoft YaHei',
          'Noto Sans SC',
          'system-ui',
          'sans-serif',
        ],
      },
      boxShadow: {
        panel: '0 12px 32px -24px rgba(34, 38, 46, 0.24)',
        float: '0 12px 28px -18px rgba(34, 38, 46, 0.22)',
      },
    },
  },
  plugins: [],
} satisfies Config
