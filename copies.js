// Marks the copy for the visitor's system, as far as the user agent names one. A handheld's
// firmware goes unnamed, an iPad has no copy, and a visitor already browsing in a Servo
// browser needs none pointed out.

// Each system's user-agent token, in order: a Kindle and an Android also name Linux.
const SYSTEMS = [
  ["kindle", /Kindle/],
  ["android", /Android/],
  ["windows", /Windows/],
  ["macos", /Macintosh/],
  ["linux", /Linux/],
];

const ua = navigator.userAgent;
// An iPad asks for sites as a Mac does; its touchscreen tells it apart.
const ipad = /Macintosh/.test(ua) && navigator.maxTouchPoints > 1;
const match = !/Servo\//.test(ua) && !ipad && SYSTEMS.find(([, token]) => token.test(ua));

if (match) document.querySelector(`.copy[data-system="${match[0]}"]`)?.classList.add("yours");
