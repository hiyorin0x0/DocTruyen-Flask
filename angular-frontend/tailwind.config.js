/** @type {import('tailwindcss').Config} */
module.exports = {
  content: ['./src/**/*.{html,ts}'],
  theme: {
    extend: {
      colors: {
        sakura: '#f27fb5',
        sakura2: '#f3d3e2',
        sakura3: '#f8c1d5',
        sakura4: '#fbe0ef',
        'dark-page': '#111319',
        'dark-menu': '#14161b',
        'dark-card': '#1c1e24',
      },
      fontFamily: {
        sans: ['Poppins', 'Roboto', 'sans-serif'],
        caveat: ['Caveat', 'cursive'],
        poppins: ['Poppins', 'sans-serif'],
        roboto: ['Roboto', 'sans-serif'],
      },
    },
  },
  plugins: [],
};
