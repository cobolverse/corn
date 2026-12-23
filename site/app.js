// SPDX-License-Identifier: MIT
// Without this file every run is on the page, one after another, and the
// kernels are plain links. With it, one shows at a time.
(function () {
  "use strict";
  var kernels = Array.from(document.querySelectorAll(".k"));

  function pop(name) {
    kernels.forEach(function (k) {
      if (k.hash === "#" + name) { k.setAttribute("aria-current", "true"); }
      else { k.removeAttribute("aria-current"); }
    });
    document.querySelectorAll(".plate").forEach(function (p) {
      p.classList.toggle("on", p.id === name);
    });
  }

  function isCommand(name) {
    return kernels.some(function (k) { return k.hash === "#" + name; });
  }

  kernels.forEach(function (k) {
    k.addEventListener("click", function (e) {
      if (e.metaKey || e.ctrlKey || e.shiftKey) { return; }
      e.preventDefault();
      var name = k.hash.slice(1);
      pop(name);
      history.replaceState(null, "", k.hash);
      var top = document.getElementById(name).getBoundingClientRect().top;
      if (top > window.innerHeight * 0.75) {
        document.getElementById(name).scrollIntoView({ block: "start" });
      }
    });
  });
  window.addEventListener("hashchange", function () {
    var name = location.hash.slice(1);
    if (isCommand(name)) { pop(name); }
  });

  document.documentElement.classList.add("js");
  var first = location.hash.slice(1);
  pop(isCommand(first) ? first : "who");

  if (navigator.clipboard) {
    document.querySelectorAll(".cmd").forEach(function (box) {
      var b = document.createElement("button");
      b.type = "button";
      b.className = "copy";
      b.textContent = "Copy";
      b.addEventListener("click", function () {
        navigator.clipboard.writeText(box.querySelector("code").textContent)
          .then(function () {
            b.textContent = "Copied";
            setTimeout(function () { b.textContent = "Copy"; }, 1600);
          });
      });
      box.appendChild(b);
    });
  }
}());
