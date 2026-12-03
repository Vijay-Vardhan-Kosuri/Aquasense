/** @type {import('tailwindcss').Config} */
export default {
  content: ["./index.html", "./src/**/*.{js,jsx}"],
  theme: {
    extend: {
      colors: {
        forest: {
          950: "#0F291E",
          900: "#1B4332",
          800: "#23533E",
          700: "#2D6A4F",
          600: "#40916C",
          500: "#52B788",
          100: "#E8F3EC",
          50: "#F4FAF6",
        },
        cream: {
          DEFAULT: "#FAF8F2",
          soft: "#F1EDE2",
          border: "#E2DCCB",
        },
        olive: {
          DEFAULT: "#6B705C",
          light: "#A5A58D",
        },
        earth: {
          amber: "#B5651D",
          terracotta: "#9C4221",
          gold: "#D97706",
        },
      },
      fontFamily: {
        sans: ["Inter", "system-ui", "-apple-system", "sans-serif"],
        serif: ["Georgia", "Cambria", "Times New Roman", "serif"],
      },
    },
  },
  plugins: [],
};
