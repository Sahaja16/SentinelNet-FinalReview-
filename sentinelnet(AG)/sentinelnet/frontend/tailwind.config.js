/** @type {import('tailwindcss').Config} */
export default {
  content: [
    "./index.html",
    "./src/**/*.{js,ts,jsx,tsx}",
  ],
  theme: {
    extend: {
      colors: {
        darkBg: '#0a0f1d',
        darkCard: '#111827',
        darkBorder: '#1e293b',
      }
    },
  },
  plugins: [],
}
