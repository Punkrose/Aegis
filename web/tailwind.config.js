/** @type {import('tailwindcss').Config} */
export default {
  content: ['./index.html', './src/**/*.{js,ts,jsx,tsx}'],
  theme: {
    extend: {
      colors: {
        aegis: {
          bg: '#0a0a0f',
          'bg-light': '#12121a',
          'bg-card': '#16161f',
          green: '#00ff88',
          blue: '#00d4ff',
          purple: '#a855f7',
          red: '#ff3366',
          orange: '#ff8c00',
          yellow: '#ffd700',
          cyan: '#00fff0',
        },
      },
      fontFamily: {
        mono: ['JetBrains Mono', 'monospace'],
        sans: ['Inter', 'sans-serif'],
      },
      animation: {
        'pulse-slow': 'pulse 3s ease-in-out infinite',
        'glow': 'glow 2s ease-in-out infinite alternate',
        'scan': 'scan 8s linear infinite',
        'float': 'float 6s ease-in-out infinite',
        'slide-up': 'slideUp 0.5s ease-out',
        'fade-in': 'fadeIn 0.3s ease-out',
      },
      keyframes: {
        glow: {
          '0%': { boxShadow: '0 0 5px rgba(0,255,136,0.3), 0 0 10px rgba(0,255,136,0.1)' },
          '100%': { boxShadow: '0 0 10px rgba(0,255,136,0.5), 0 0 20px rgba(0,255,136,0.2), 0 0 40px rgba(0,255,136,0.1)' },
        },
        scan: {
          '0%': { transform: 'translateY(-100%)' },
          '100%': { transform: 'translateY(100%)' },
        },
        float: {
          '0%, 100%': { transform: 'translateY(0px)' },
          '50%': { transform: 'translateY(-10px)' },
        },
        slideUp: {
          '0%': { opacity: '0', transform: 'translateY(20px)' },
          '100%': { opacity: '1', transform: 'translateY(0)' },
        },
        fadeIn: {
          '0%': { opacity: '0' },
          '100%': { opacity: '1' },
        },
      },
      boxShadow: {
        'glow-green': '0 0 15px rgba(0,255,136,0.3), 0 0 30px rgba(0,255,136,0.1)',
        'glow-blue': '0 0 15px rgba(0,212,255,0.3), 0 0 30px rgba(0,212,255,0.1)',
        'glow-red': '0 0 15px rgba(255,51,102,0.3), 0 0 30px rgba(255,51,102,0.1)',
      },
    },
  },
  plugins: [],
}
