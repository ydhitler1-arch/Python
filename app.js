(() => {
  "use strict";
  const toggle = document.getElementById("nav-toggle");
  const navigation = document.getElementById("site-nav");
  if (!toggle || !navigation) return;

  toggle.addEventListener("click", () => {
    const isOpen = navigation.classList.toggle("open");
    toggle.setAttribute("aria-expanded", String(isOpen));
  });
})();
