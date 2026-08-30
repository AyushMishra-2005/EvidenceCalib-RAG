/** @type {import('tailwindcss').Config} */
export default {
  content: [
    "./index.html",
    "./src/**/*.{js,ts,jsx,tsx}",
  ],
  theme: {
    extend: {
      colors: {
        'deep-void': '#060908',
        'panel-dark': '#0e1612',
        'input-field': '#1a2a22',
        'cyan-teal': '#34d399',
        'light-text': '#eef7f0',
        'muted-text': '#9bb3a4',
        'dim-text': '#5a7a6a',
        'success': '#34d399',
        'danger': '#ff5470',
        'warning': '#f59e0b',
        'subtle': '#1e3026',
      },
      fontFamily: {
        'inter': ['Inter', 'sans-serif'],
      },
    },
  },
  plugins: [],
}