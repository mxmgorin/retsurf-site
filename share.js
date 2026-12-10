// Share button: the system's share sheet where there is one, else the page's link copied to
// the clipboard. The button stays hidden in a browser with neither.

const button = document.querySelector(".share");
const label = button.textContent;
const url = document.querySelector('meta[property="og:url"]').content;
// How long the button reports a copied link before it reads as a share button again.
const COPIED_MS = 2000;

if (navigator.share || navigator.clipboard) {
  button.addEventListener("click", async () => {
    try {
      if (navigator.share) {
        await navigator.share({ title: document.title, url });
      } else {
        await navigator.clipboard.writeText(url);
        button.textContent = "Link copied";
        setTimeout(() => (button.textContent = label), COPIED_MS);
      }
    } catch {
      // A dismissed share sheet rejects.
    }
  });
  button.hidden = false;
}
