// The cover's handheld plays the app: its buttons do what they do in retsurf by default,
// pressed by a click, or by a key or a pad button while it has focus. Once a visit it boots
// first, and untouched it then demos itself while in view; motion reduced or frames spared,
// it does neither.

import { SPARE_FRAMES } from "./engine.js";

const device = document.querySelector(".console");
const screen = device.querySelector(".screen img");
const cursor = device.querySelector(".cursor");
const toast = device.querySelector(".toast");
const toastKey = toast.querySelector(".btn");
const toastText = toast.querySelector("span");

// Each screen is one of the app's screenshots; an overlay sits over the page it opened on.
const SHOTS = { home: "start-page", page: "page", hints: "hints", keyboard: "keyboard", game: "game-mode" };
const CURSOR_STEP = 6;
const CURSOR_LINGER_MS = 1500;
const TOAST_MS = 1800;
const PRESS_MS = 160;
const DEMO_START_MS = 2500;
const DEMO_STEP_MS = 1700;
const DEMO = ["right", "right", "down", "a", "y", "b", "x", "b", "start", "b", "l1"];

let history = ["home"];
let at = 0;
let overlay = null;
let pos = { x: 50, y: 40 };
let cursorTimer;
let toastTimer;

const show = (name) => {
  screen.setAttribute("src", screen.getAttribute("src").replace(/[^/]+\.png$/, `${SHOTS[name]}.png`));
};
const current = () => overlay ?? history[at];

const say = (button, text) => {
  toastKey.textContent = button;
  toastText.textContent = text;
  toast.classList.add("on");
  clearTimeout(toastTimer);
  toastTimer = setTimeout(() => toast.classList.remove("on"), TOAST_MS);
};

const showCursor = () => {
  cursor.style.left = `${pos.x}%`;
  cursor.style.top = `${pos.y}%`;
  cursor.classList.add("on");
  clearTimeout(cursorTimer);
  cursorTimer = setTimeout(() => cursor.classList.remove("on"), CURSOR_LINGER_MS);
};

const go = (name) => {
  history = history.slice(0, at + 1);
  history.push(name);
  at = history.length - 1;
  show(name);
};

const open = (name, button, text) => {
  overlay = name;
  show(name);
  say(button, text);
};

const MOVES = { up: [0, -1], down: [0, 1], left: [-1, 0], right: [1, 0] };

// What each button does, as the app binds it by default.
const ACTIONS = {
  up: () => move("up"),
  down: () => move("down"),
  left: () => move("left"),
  right: () => move("right"),
  a: () => {
    showCursor();
    cursor.classList.add("press");
    setTimeout(() => cursor.classList.remove("press"), PRESS_MS);
    if (overlay) return say("A", "Confirm");
    if (current() === "home") {
      go("page");
      return say("A", "Open the link");
    }
    say("A", "Click");
  },
  b: () => {
    if (overlay) {
      overlay = null;
      show(current());
      return say("B", "Close");
    }
    back("B");
  },
  x: () => open("keyboard", "X", "Keyboard"),
  y: () => open("hints", "Y", "Link hints"),
  l1: () => back("L1"),
  r1: () => {
    if (overlay || at === history.length - 1) return say("R1", "Forward");
    at += 1;
    show(current());
    say("R1", "Forward");
  },
  start: () => open("game", "Start", "Quick Access"),
  select: () => say("Select", "Quick Tabs"),
};

function move(dir) {
  if (overlay) return say("D-pad", "Move");
  const [dx, dy] = MOVES[dir];
  pos = { x: Math.min(95, Math.max(5, pos.x + dx * CURSOR_STEP)), y: Math.min(95, Math.max(5, pos.y + dy * CURSOR_STEP)) };
  showCursor();
}

function back(button) {
  overlay = null;
  if (at > 0) at -= 1;
  show(current());
  say(button, "Back");
}

const press = (name) => {
  const el = device.querySelector(`[data-btn="${name}"]`);
  if (el) {
    el.classList.add("pressed");
    setTimeout(() => el.classList.remove("pressed"), PRESS_MS);
  }
  ACTIONS[name]();
};

// The demo runs until the visitor presses anything, and only while the device is in view.
let demoStep = 0;
let demoTimer;
let inView = false;
const stopDemo = () => {
  clearInterval(demoTimer);
  demoTimer = null;
  demo.stopped = true;
};
// Motion the visitor would rather skip, or frames the engine cannot spare.
const QUIET = SPARE_FRAMES || matchMedia("(prefers-reduced-motion: reduce)").matches;
const demo = { stopped: QUIET };
const runDemo = () => {
  if (demo.stopped || demoTimer || !inView || device.classList.contains("booting")) return;
  demoTimer = setInterval(() => {
    press(DEMO[demoStep]);
    demoStep = (demoStep + 1) % DEMO.length;
  }, DEMO_STEP_MS);
};
new IntersectionObserver(([entry]) => {
  inView = entry.isIntersecting;
  if (inView) setTimeout(runDemo, DEMO_START_MS);
  else {
    clearInterval(demoTimer);
    demoTimer = null;
  }
}).observe(device);

// The stylesheet plays the boot while the device is marked booting; its last animation ends
// it, and the visitor's first press skips it.
const BOOTED = "console-booted";
const bootedBefore = () => {
  try {
    return sessionStorage.getItem(BOOTED) !== null;
  } catch {
    return true;
  }
};
const finishBoot = () => {
  if (!device.classList.contains("booting")) return;
  device.classList.remove("booting");
  setTimeout(runDemo, DEMO_START_MS);
};
if (!QUIET && !bootedBefore()) {
  device.classList.add("booting");
  try {
    sessionStorage.setItem(BOOTED, "");
  } catch {}
  device.querySelector(".boot").addEventListener("animationend", (ev) => {
    if (ev.animationName === "boot-out") finishBoot();
  });
}
const takeOver = () => {
  finishBoot();
  stopDemo();
};

device.addEventListener("click", (ev) => {
  const btn = ev.target.closest("[data-btn]");
  if (!btn) return finishBoot();
  takeOver();
  press(btn.dataset.btn);
});

const KEYS = {
  ArrowUp: "up", ArrowDown: "down", ArrowLeft: "left", ArrowRight: "right",
  Enter: "a", Backspace: "b", a: "a", b: "b", x: "x", y: "y", q: "l1", e: "r1", s: "start", Tab: null,
};
device.addEventListener("keydown", (ev) => {
  const name = KEYS[ev.key];
  if (!name) return;
  ev.preventDefault();
  ev.stopPropagation();
  takeOver();
  press(name);
});

// Pad buttons arrive as "pad" events while the device has focus.
device.addEventListener("pad", (ev) => {
  if (!(ev.detail in ACTIONS)) return;
  takeOver();
  press(ev.detail);
});
