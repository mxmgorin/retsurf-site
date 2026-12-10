// Vimium-style link hints, drawn like the app's: F labels every link in view, typing a label
// follows that link, Backspace takes a key back, Escape cancels. Opened from a pad, the labels
// are its buttons instead, as the app's are. A key a link shows outside hint mode follows it.

// For its side effect: marking the input in use, which the page's labels follow.
import "./input.js";

const KEYS = [..."sadfjklewcmpgh"];
// The pad's hint buttons, as the app labels them: A and B stay confirm and cancel.
const PAD = ["x", "y", "l1", "r1", "up", "down", "left", "right"];
const PAD_LABELS = { x: "X", y: "Y", l1: "L1", r1: "R1", up: "\u25B2", down: "\u25BC", left: "\u25C4", right: "\u25BA" };

let active = null;

// Labels of one length from `alphabet`, as arrays of its symbols, so none is a prefix of another.
const labelsFor = (n, alphabet) =>
  n <= alphabet.length
    ? alphabet.slice(0, n).map((a) => [a])
    : alphabet.flatMap((a) => alphabet.map((b) => [a, b])).slice(0, n);

const show = (symbols, pad) => symbols.map((s) => (pad ? `<b>${PAD_LABELS[s]}</b>` : s)).join("");

const inView = (r) =>
  r.width > 0 && r.height > 0 && r.bottom > 0 && r.right > 0 && r.top < innerHeight && r.left < innerWidth;

// The page's zoom: rects come in viewport pixels, while the labels sit inside the zoom.
const pageZoom = () => parseFloat(getComputedStyle(document.documentElement).zoom) || 1;

// Labels every link in view, from the pad's buttons when `pad`, else from the keys.
export const showHints = (pad = false) => {
  const zoom = pageZoom();
  const links = [...document.querySelectorAll("a[href]")].filter((a) => inView(a.getBoundingClientRect()));
  const layer = document.createElement("div");
  layer.className = "hints";
  const entries = labelsFor(links.length, pad ? PAD : KEYS).map((label, i) => {
    const rect = links[i].getBoundingClientRect();
    const r = { left: rect.left / zoom, top: rect.top / zoom, width: rect.width / zoom, height: rect.height / zoom };
    const box = document.createElement("div");
    box.className = "hint-box";
    Object.assign(box.style, { left: r.left + "px", top: r.top + "px", width: r.width + "px", height: r.height + "px" });
    const tag = document.createElement("span");
    tag.className = "hint-label";
    tag.innerHTML = show(label, pad);
    Object.assign(tag.style, { left: Math.max(0, r.left - 6) + "px", top: Math.max(0, r.top - 9) + "px" });
    layer.append(box, tag);
    return { label, link: links[i], box, tag };
  });
  document.body.append(layer);
  active = { layer, entries, typed: [], pad };
};

export const hideHints = () => {
  active?.layer.remove();
  active = null;
};

export const hinting = () => active !== null;

const updateHints = () => {
  const { entries, typed, pad } = active;
  const starts = (label) => typed.every((s, i) => label[i] === s);
  const hits = entries.filter((e) => starts(e.label));
  if (hits.length === 1 && hits[0].label.length === typed.length) {
    hideHints();
    hits[0].link.click();
    return;
  }
  for (const e of entries) {
    const hit = starts(e.label);
    e.box.hidden = e.tag.hidden = !hit;
    if (hit) e.tag.innerHTML = `<i>${show(typed, pad)}</i>${show(e.label.slice(typed.length), pad)}`;
  }
};

// Types one symbol of a label: a key, or a pad button of PAD.
export const pushLabel = (symbol) => {
  if (!(active.pad ? PAD : KEYS).includes(symbol)) return false;
  active.typed.push(symbol);
  updateHints();
  return true;
};

addEventListener("keydown", (ev) => {
  if (ev.ctrlKey || ev.metaKey || ev.altKey || ev.target.closest?.("input, textarea, [contenteditable]")) return;
  const key = ev.key.toLowerCase();
  if (!active) {
    const link = document.querySelector(`a[data-key="${CSS.escape(key)}"]`);
    if (key === "f") showHints();
    else if (link) link.click();
    else return;
  } else if (key === "escape") {
    hideHints();
  } else if (key === "backspace") {
    active.typed.pop();
    updateHints();
  } else if (active.pad || !pushLabel(key)) {
    return;
  }
  ev.preventDefault();
});

// The labels are pinned to where the links were.
addEventListener("scroll", hideHints, { passive: true });
addEventListener("resize", hideHints);
