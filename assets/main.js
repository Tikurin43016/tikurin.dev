(function () {
  "use strict";

  var d = new Date();
  var DAYS = ["Sun", "Mon", "Tue", "Wed", "Thu", "Fri", "Sat"];
  var MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"];
  function pad(n) { return String(n).padStart(2, "0"); }

  /* Last login 行 (旧プレースホルダーページと同じ書式) */
  var ll = document.getElementById("lastlogin");
  if (ll) {
    ll.textContent = "Last login: " + DAYS[d.getDay()] + " " + MONTHS[d.getMonth()] + " " +
      d.getDate() + " " + pad(d.getHours()) + ":" + pad(d.getMinutes()) + ":" + pad(d.getSeconds()) +
      " " + d.getFullYear();
  }

  /* 著作権表示の年 */
  var year = document.getElementById("year");
  if (year) year.textContent = String(d.getFullYear());

  /* 接続を切る / Reconnect (旧ページの演出を踏襲) */
  var term = document.getElementById("term");
  var bye = document.getElementById("bye");
  var reconnect = document.getElementById("reconnect");
  var header = document.querySelector(".site-header");
  var triggers = [document.getElementById("exitx"), document.getElementById("exitbtn")].filter(Boolean);
  var closed = false;

  function disconnect(trigger) {
    if (closed) return;
    closed = true;
    triggers.forEach(function (b) { b.disabled = true; });

    if (trigger.id === "exitbtn") {
      var out = document.createElement("p");
      out.className = "logout";
      out.textContent = "logout";
      trigger.parentNode.insertBefore(out, trigger.nextSibling);
    }

    term.classList.add("closed");
    setTimeout(function () {
      term.style.display = "none";
      bye.hidden = false;
      document.documentElement.style.overflow = "hidden";
      if ("inert" in HTMLElement.prototype && header) {
        header.inert = true;
      }
      reconnect.focus();
    }, 260);
  }

  triggers.forEach(function (b) {
    b.addEventListener("click", function () { disconnect(b); });
  });

  if (reconnect) {
    reconnect.addEventListener("click", function () { location.reload(); });
  }

  /* ナビの現在位置 */
  var navLinks = Array.prototype.slice.call(document.querySelectorAll(".site-nav a"));
  var map = {};
  navLinks.forEach(function (a) {
    map[a.getAttribute("href").slice(1)] = a;
  });
  var targets = Object.keys(map)
    .map(function (id) { return document.getElementById(id); })
    .filter(Boolean);

  function updateNav() {
    var pos = window.scrollY + window.innerHeight * 0.3;
    var active = null;
    targets.forEach(function (t) {
      if (t.offsetTop <= pos) active = t;
    });
    navLinks.forEach(function (a) { a.removeAttribute("aria-current"); });
    if (active && map[active.id]) {
      map[active.id].setAttribute("aria-current", "true");
    }
  }

  if (targets.length) {
    window.addEventListener("scroll", updateNav, { passive: true });
    window.addEventListener("resize", updateNav, { passive: true });
    updateNav();
  }
})();
