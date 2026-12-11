// Lays out the hero's badges: one row when all fit, else two even columns, else one.
// Wrapping on its own can leave a row of three over one.

const trust = document.querySelector(".trust");

// Sets the badges in the most columns that fit the row.
const layout = () => {
  // Unset first: a free-wrapping row shows whether all fit on one line.
  delete trust.dataset.cols;
  const shown = [...trust.querySelectorAll(".badge.filled")];
  if (shown.every((b) => b.offsetTop === shown[0].offsetTop)) return;
  const room = trust.clientWidth;
  trust.dataset.cols = "2";
  if (trust.offsetWidth > room) trust.dataset.cols = "1";
};

addEventListener("resize", layout);
// Badges change width as their values arrive and as faces load or switch with the theme.
const observer = new ResizeObserver(layout);
for (const value of trust.querySelectorAll(".badge b")) observer.observe(value);
