/** @type {import('tailwindcss').Config} */
export default {
  content: ['./index.html', './src/**/*.{js,ts,jsx,tsx}'],
  darkMode: 'class',
  theme: {
    extend: {
      colors: {
        cyber: {
          bg: '#0a0a1a',
          card: '#0f0f2d',
          border: '#1a1a4e',
          accent: '#e94560',
          blue: '#0f3460',
          glow: '#16213e',
          text: '#a8b2d8',
          green: '#00ff88',
          yellow: '#ffd700',
          red: '#ff4757',
        },
      },
      fontFamily: {
        mono: ['JetBrains Mono', 'Fira Code', 'monospace'],
      },
      animation: {
        'pulse-slow': 'pulse 3s cubic-bezier(0.4, 0, 0.6, 1) infinite',
        'glow': 'glow 2s ease-in-out infinite alternate',
        'scan': 'scan 2s linear infinite',
      },
      keyframes: {
        glow: {
          from: { boxShadow: '0 0 5px #e94560, 0 0 10px #e94560' },
          to: { boxShadow: '0 0 20px #e94560, 0 0 40px #e94560' },
        },
        scan: {
          '0%': { transform: 'translateY(-100%)' },
          '100%': { transform: 'translateY(100vh)' },
        },
      },
      backgroundImage: {
        'grid-pattern': "linear-gradient(rgba(26,26,78,0.3) 1px, transparent 1px), linear-gradient(90deg, rgba(26,26,78,0.3) 1px, transparent 1px)",
      },
    },
  },
  plugins: [],
}
