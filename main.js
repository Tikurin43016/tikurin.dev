/* Tikurin | tikurin.dev : カラーテーマ切替とフッター年 */
(function () {
  "use strict";

  var root = document.documentElement;
  var KEY = "tikurin-theme";
  var LIGHT_BG = "#f6f3ec";
  var DARK_BG = "#171510";
  var meta = document.querySelector('meta[name="theme-color"]');
  var btn = document.getElementById("theme-toggle");

  function systemTheme() {
    if (window.matchMedia && window.matchMedia("(prefers-color-scheme: dark)").matches) {
      return "dark";
    }
    return "light";
  }

  function storedTheme() {
    try {
      var v = window.localStorage.getItem(KEY);
      return v === "dark" || v === "light" ? v : null;
    } catch (e) {
      return null;
    }
  }

  function applyTheme(theme, save) {
    root.setAttribute("data-theme", theme);
    if (meta) {
      meta.setAttribute("content", theme === "dark" ? DARK_BG : LIGHT_BG);
    }
    if (btn) {
      btn.setAttribute("aria-pressed", theme === "dark" ? "true" : "false");
    }
    if (save) {
      try {
        window.localStorage.setItem(KEY, theme);
      } catch (e) {
        /*保存できない環境では記憶しない*/
      }
    }
  }

  applyTheme(storedTheme() || systemTheme(), false);

  if (window.matchMedia) {
    var mq = window.matchMedia("(prefers-color-scheme: dark)");
    var onOsChange = function () {
      if (!storedTheme()) {
        applyTheme(systemTheme(), false);
      }
    };
    if (mq.addEventListener) {
      mq.addEventListener("change", onOsChange);
    } else if (mq.addListener) {
      mq.addListener(onOsChange);
    }
  }

  if (btn) {
    btn.addEventListener("click", function () {
      var next = root.getAttribute("data-theme") === "dark" ? "light" : "dark";
      var reduce = window.matchMedia &&
        window.matchMedia("(prefers-reduced-motion: reduce)").matches;
      var apply = function () {
        applyTheme(next, true);
      };
      if (document.startViewTransition && !reduce) {
        document.startViewTransition(apply);
      } else {
        apply();
      }
    });
  }

  var year = document.getElementById("year");
  if (year) {
    year.textContent = String(new Date().getFullYear());
  }
})();
