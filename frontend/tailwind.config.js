/** @type {import('tailwindcss').Config} */
export default {
  content: ["./index.html", "./src/**/*.{js,ts,jsx,tsx}"],
  theme: {
    extend: {
      fontFamily: { sans: ['Manrope', 'ui-sans-serif', 'system-ui'] },
      colors: {
        navy: { 950: '#0b1f3a', 900: '#102a4c', 800: '#163a66' },
        teal: { 600: '#0f766e', 500: '#14a3a1', 50: '#f0fdfa' }
      },
      boxShadow: { card: '0 1px 2px rgba(16,42,76,0.06), 0 8px 24px rgba(16,42,76,0.06)' }
    },
  },
  plugins: [],
}
