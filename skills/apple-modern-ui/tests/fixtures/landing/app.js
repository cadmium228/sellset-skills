const THEME_KEY = "fixture-theme";
const root = document.documentElement;
const themePicker = document.getElementById("theme-picker");
const themeInputs = document.querySelectorAll('#theme-picker input[name="theme"]');
const themeMeta = document.getElementById("theme-color");
const systemDark = window.matchMedia("(prefers-color-scheme: dark)");

function readTheme() {
  try {
    const value = localStorage.getItem(THEME_KEY);
    return value === "light" || value === "dark" ? value : "system";
  } catch (error) {
    return "system";
  }
}

function applyTheme(value) {
  if (value === "light" || value === "dark") root.dataset.theme = value;
  else delete root.dataset.theme;

  const dark = value === "dark" || (value === "system" && systemDark.matches);
  if (themeMeta) themeMeta.content = dark ? themeMeta.dataset.dark : themeMeta.dataset.light;
}

const initialTheme = readTheme();
themeInputs.forEach((input) => {
  input.checked = input.value === initialTheme;
  input.addEventListener("change", () => {
    if (!input.checked) return;
    try {
      if (input.value === "system") localStorage.removeItem(THEME_KEY);
      else localStorage.setItem(THEME_KEY, input.value);
    } catch (error) {}
    applyTheme(input.value);
  });
});

applyTheme(initialTheme);
systemDark.addEventListener("change", () => {
  if (!root.dataset.theme) applyTheme("system");
});
if (themePicker && themeInputs.length) themePicker.hidden = false;

const sheet = document.getElementById("menu");
const menuButton = document.getElementById("menu-btn");
const headerNav = document.querySelector(".header__nav");

if (sheet && menuButton && headerNav && typeof sheet.showModal === "function" &&
    sheet.querySelector("nav a[href]") && headerNav.querySelector("a[href]")) {
  const narrow = window.matchMedia("(max-width: 42rem)");
  const syncScrollLock = () => root.classList.toggle("menu-open", sheet.open);

  function syncNavigation() {
    const focused = document.activeElement;
    const closing = !narrow.matches && sheet.open;
    const moveToMenu = narrow.matches && headerNav.contains(focused);
    const moveToNav = closing || (!narrow.matches && focused === menuButton);
    const href = closing ? focused?.closest("a[href]")?.href : null;
    headerNav.hidden = narrow.matches;
    menuButton.hidden = !narrow.matches;

    if (closing) {
      sheet.close();
      syncScrollLock();
    }
    if (moveToMenu) menuButton.focus();
    if (moveToNav) {
      const links = Array.from(headerNav.querySelectorAll("a[href]"))
        .filter(link => link.getClientRects().length);
      (links.find(link => link.href === href) || links[0])?.focus();
    }
  }

  menuButton.addEventListener("click", () => {
    sheet.showModal();
    syncScrollLock();
  });
  sheet.querySelectorAll('[data-close], a[href^="#"]').forEach((target) => {
    target.addEventListener("click", () => sheet.close());
  });
  sheet.addEventListener("close", syncScrollLock);
  sheet.addEventListener("toggle", syncScrollLock);
  narrow.addEventListener("change", syncNavigation);
  syncNavigation();
}
