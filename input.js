// The input in use, keyboard or gamepad, as html[data-input]: every label on the page shows
// its key or its pad button to match. Without either yet, a touch screen shows neither.

const root = document.documentElement;

// Marks `kind`, "keys" or "pad", as the input in use.
export const use = (kind) => {
  root.dataset.input = kind;
};

addEventListener("keydown", (ev) => {
  if (!["Shift", "Control", "Alt", "Meta"].includes(ev.key)) use("keys");
});
