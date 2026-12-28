/** @type {import('tailwindcss').Config} */
export default {
  darkMode: "class",
  content: ["./index.html", "./src/**/*.{js,ts,jsx,tsx}"],
  theme: {
    extend: {
      colors: {
        navy: {
          950: "#061121",
          900: "#0A192F",
          800: "#112D4E",
          700: "#1B3B6F",
        },
      },
    },
  },
  plugins: [],
};
