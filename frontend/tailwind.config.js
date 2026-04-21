/** @type {import('tailwindcss').Config} */
export default {
  content: ['./index.html', './src/**/*.{js,ts,jsx,tsx}'],
  theme: {
    extend: {
      colors: {
        primary: {
          50: '#eef2ff',
          100: '#e0e7ff',
          500: '#6366f1',
          600: '#4F46E5',
          700: '#4338ca',
          900: '#312e81',
        },
        accent: {
          500: '#8b5cf6',
          600: '#7C3AED',
        },
        success: {
          500: '#10b981',
          600: '#059669',
        },
        warn: {
          500: '#F59E0B',
        },
        danger: {
          500: '#ef4444',
          600: '#DC2626',
        },
      },
      fontFamily: {
        sans: ['Inter', 'system-ui', 'sans-serif'],
        mono: ['JetBrains Mono', 'monospace'],
      },
    },
  },
  plugins: [],
}
