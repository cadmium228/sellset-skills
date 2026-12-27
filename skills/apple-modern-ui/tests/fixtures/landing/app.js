const root = document.documentElement;
root.classList.replace("no-js", "js");

const sheet = document.getElementById("menu");
const menuButton = document.getElementById("menu-btn");
if (typeof sheet.showModal === "function") {
  menuButton.addEventListener("click", () => {
    sheet.showModal();
    root.classList.add("menu-open");
  });
  sheet.querySelectorAll('[data-close], a[href^="#"]').forEach((target) => {
    target.addEventListener("click", () => sheet.close());
  });
  sheet.addEventListener("close", () => root.classList.toggle("menu-open", sheet.open));
  menuButton.hidden = false;
}

const themeButton = document.getElementById("theme-btn");
function applyTheme(dark) {
  root.dataset.theme = dark ? "dark" : "light";
  themeButton.setAttribute("aria-pressed", String(dark));
}
let saved;
try { saved = localStorage.getItem("fixture-theme"); } catch {}
applyTheme(saved ? saved === "dark" : matchMedia("(prefers-color-scheme: dark)").matches);
themeButton.addEventListener("click", () => {
  applyTheme(root.dataset.theme !== "dark");
  try { localStorage.setItem("fixture-theme", root.dataset.theme); } catch {}
});
themeButton.hidden = false;
