(function () {
  "use strict";

  let beforePrint;

  window.addEventListener("beforeprint", function () {
    if (beforePrint) return;
    beforePrint = Array.from(document.querySelectorAll(".al-exal-note details"), function (detail) {
      return { detail: detail, open: detail.open };
    });
    beforePrint.forEach(function (state) { state.detail.open = true; });
  });

  window.addEventListener("afterprint", function () {
    if (!beforePrint) return;
    beforePrint.forEach(function (state) { state.detail.open = state.open; });
    beforePrint = undefined;
  });
}());
