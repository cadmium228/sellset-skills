const root = document.documentElement;
root.classList.replace("no-js", "js");

const sheet = document.getElementById("menu");
document.getElementById("menu-btn").addEventListener("click", () => sheet.showModal());
sheet.querySelector("[data-close]").addEventListener("click", () => sheet.close());
sheet.addEventListener("toggle", () => {
  root.classList.toggle("menu-open", sheet.open);
});

document.getElementById("theme-btn").addEventListener("click", () => {
  root.dataset.theme = root.dataset.theme === "dark" ? "light" : "dark";
});
