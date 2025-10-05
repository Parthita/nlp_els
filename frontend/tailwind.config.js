/** @type {import('tailwindcss').Config} */
export default {
  content: [
    "./index.html",
    "./src/**/*.{js,ts,jsx,tsx}",
  ],
  theme: {
    extend: {
      fontFamily: {
        mono: ['JetBrains Mono', 'Fira Code', 'Consolas', 'monospace'],
      },
      colors: {
        terminal: {
          bg: '#000000',
          text: '#ffffff',
          accent1: '#dc2626', // red-600
          accent2: '#f97316', // orange-500
          accent3: '#facc15', // yellow-400
          dim: '#666666',
        }
      }
    },
  },
  plugins: [],
}