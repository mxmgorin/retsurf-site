// Gamepad buttons, as in the app: a face button presses the link that shows it, Y labels
// the links in view with pad buttons, which then type a label, and B cancels. A focused
// element marked data-takes-pad gets every button instead, as a "pad" event.

import { SPARE_FRAMES } from "./engine.js";
import { hideHints, hinting, pushLabel, showHints } from "./hints.js";
import { use } from "./input.js";

// The standard mapping's buttons, the face ones labelled the Xbox way.
const BUTTONS = { a: 0, b: 1, x: 2, y: 3, l1: 4, r1: 5, select: 8, start: 9, up: 12, down: 13, left: 14, right: 15 };

const held = new Set();

let polling = false;

const press = (name) => {
  use("pad");
  const taker = document.activeElement?.closest("[data-takes-pad]");
  if (taker) {
    taker.dispatchEvent(new CustomEvent("pad", { detail: name }));
  } else if (hinting()) {
    if (name === "b") hideHints();
    else pushLabel(name);
  } else if (name === "y") {
    showHints(true);
  } else {
    document.querySelector(`a[data-pad="${name}"]`)?.click();
  }
};

// The Gamepad API has no button events: polls once a frame until no pad is left.
const poll = () => {
  const pads = navigator.getGamepads().filter(Boolean);
  if (!pads.length) {
    polling = false;
    return;
  }
  for (const [name, button] of Object.entries(BUTTONS)) {
    const down = pads.some((p) => p.buttons[button]?.pressed);
    if (down && !held.has(name)) press(name);
    if (down) held.add(name);
    else held.delete(name);
  }
  requestAnimationFrame(poll);
};

if (!SPARE_FRAMES) {
  addEventListener("gamepadconnected", () => {
    use("pad");
    if (!polling) {
      polling = true;
      requestAnimationFrame(poll);
    }
  });
}
