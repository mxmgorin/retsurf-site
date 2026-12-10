// The site's theme, one of the app's color schemes: a picked one is kept in this browser,
// and without one the page opens in Retro's Surf; Auto lets the system's light or dark
// decide. A scheme of the Retro group also brings its look. The head picks both up before
// the page paints.

const KEY = "theme";
const LOOK = "look";
const root = document.documentElement;
const menu = document.querySelector(".theme-menu");
const label = menu.querySelector(".theme-name");
// The menu's rows and any other picker on the page, kept in step.
const picks = [...document.querySelectorAll("[data-theme-pick]")];
const themeColor = document.querySelector('meta[name="theme-color"]');
const shots = [...document.querySelectorAll('img[src*="images/shots/"]')];

const show = () => {
  const current = root.dataset.theme ?? "";
  for (const pick of picks) {
    const on = pick.dataset.themePick === current;
    pick.classList.toggle("current", on);
    pick.setAttribute(pick.getAttribute("role") === "menuitemradio" ? "aria-checked" : "aria-pressed", on);
    if (on) label.textContent = pick.textContent;
  }
  const style = getComputedStyle(root);
  if (themeColor) themeColor.content = style.getPropertyValue("--bg").trim();
  // The app's screenshots in the scheme in force, the system's choice included.
  const scheme = style.getPropertyValue("--scheme").trim();
  for (const img of shots) {
    const src = img.getAttribute("src").replace(/shots\/[^/]+\//, `shots/${scheme}/`);
    if (scheme && src !== img.getAttribute("src")) img.setAttribute("src", src);
  }
};

const remember = (key, value) => {
  try {
    if (value) localStorage.setItem(key, value);
    else localStorage.removeItem(key);
  } catch {}
};

for (const pick of picks) {
  pick.addEventListener("click", () => {
    const theme = pick.dataset.themePick;
    const look = pick.dataset.look ?? pick.closest(".theme-group")?.dataset.look;
    // Auto is kept as an empty pick, apart from none at all, which opens the default.
    try {
      localStorage.setItem(KEY, theme);
    } catch {}
    remember(LOOK, look);
    if (theme) root.dataset.theme = theme;
    else delete root.dataset.theme;
    if (look) root.dataset.look = look;
    else delete root.dataset.look;
    show();
  });
}

matchMedia("(prefers-color-scheme: light)").addEventListener?.("change", show);
menu.hidden = false;
show();
