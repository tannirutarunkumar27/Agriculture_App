/** Paddy & Marigold tokens are CSS variables (see src/index.css) so light/dark follow the system. */
const v = (name) => `var(--${name})`;
export default {
  content: ["./index.html", "./src/**/*.{ts,tsx}"],
  theme: {
    extend: {
      colors: {
        paper: v("paper"), surface: v("surface"), ink: v("ink"), ink2: v("ink-2"), rule: v("rule"),
        haldi: v("haldi"), onhaldi: v("on-haldi"), paddy: v("paddy"), amber: v("amber"), laterite: v("laterite"),
        goodbg: v("good-bg"), warnbg: v("warn-bg"), badbg: v("bad-bg"), focus: v("focus"),
      },
      fontFamily: { sans: ["var(--sans)"], mono: ["var(--mono)"], display: ["var(--display)"] },
      borderRadius: { card: "6px", row: "4px" },
    },
  },
  plugins: [],
};
