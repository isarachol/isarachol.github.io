/* Shared behavior for every page:
   1. builds the header and footer (so the menu is written once, here)
   2. mobile menu toggle
   3. image lightbox
   4. project filters (Projects page)
   5. reveal-on-scroll
   Each page sets <html data-root="..."> to "" (top level) or "../" (one folder down). */

(() => {
  const root = document.documentElement.dataset.root || "";
  const page = document.body.dataset.page || "";
  document.documentElement.classList.remove("no-js");

  // ---- Edit links here; every page picks them up. ----
  const LINKS = {
    email: "mailto:isara.cholaseuk@gmail.com",
    linkedin: "https://www.linkedin.com/in/isara-cholaseuk-6647b01b9",
    github: "https://github.com/isarachol",
    resume: root + "assets/Isara_Cholaseuk_Resume.pdf",
  };

  const NAV = [
    { id: "projects", label: "Projects", href: "projects/index.html" },
    { id: "research", label: "Research", href: "research.html" },
    { id: "experience", label: "Experience", href: "experience.html" },
    { id: "about", label: "About", href: "about.html" },
  ];

  // ---- 1. Header & footer ----
  const header = document.getElementById("site-header");
  if (header) {
    header.className = "site-header";
    header.innerHTML = `
      <nav class="nav wrap" aria-label="Main">
        <a class="brand" href="${root}index.html">
          <svg class="brand-mark" viewBox="0 0 64 64" aria-hidden="true"><rect width="64" height="64" rx="14" fill="#1d2230"/><rect x="12" y="15" width="9" height="34" fill="#f6f1e7"/><path d="M48.49 23.51A12 12 0 1 0 48.49 40.49" fill="none" stroke="#f6f1e7" stroke-width="9"/><circle cx="52" cy="32" r="4.6" fill="#d4541f"/></svg>
          <span>Isara (Tan) Cholaseuk<small>Mechanisms to Motion Planning</small></span>
        </a>
        <button class="nav-toggle" aria-expanded="false" aria-controls="nav-links">Menu</button>
        <ul class="nav-links" id="nav-links">
          ${NAV.map(n => `<li><a href="${root}${n.href}"${n.id === page ? ' aria-current="page"' : ""}>${n.label}</a></li>`).join("")}
          <li><a class="btn btn--primary btn--small" href="${LINKS.resume}" target="_blank" rel="noopener">Resume</a></li>
        </ul>
      </nav>`;
    const toggle = header.querySelector(".nav-toggle");
    const links = header.querySelector(".nav-links");
    toggle.addEventListener("click", () => {
      const open = links.classList.toggle("is-open");
      toggle.setAttribute("aria-expanded", String(open));
      toggle.textContent = open ? "Close" : "Menu";
    });
    const onScroll = () => header.classList.toggle("is-scrolled", window.scrollY > 8);
    onScroll();
    window.addEventListener("scroll", onScroll, { passive: true });
  }

  const footer = document.getElementById("site-footer");
  if (footer) {
    footer.className = "site-footer";
    footer.innerHTML = `
      <div class="wrap footer-grid">
        <p style="margin:0">© ${new Date().getFullYear()} Isara (Tan) Cholaseuk</p>
        <ul class="footer-links">
          <li><a href="${LINKS.email}">Email</a></li>
          <li><a href="${LINKS.linkedin}" target="_blank" rel="noopener">LinkedIn</a></li>
          <li><a href="${LINKS.github}" target="_blank" rel="noopener">GitHub</a></li>
          <li><a href="${LINKS.resume}" target="_blank" rel="noopener">Resume</a></li>
        </ul>
      </div>`;
  }

  // Any element with data-link="email|linkedin|github|resume" gets the right href.
  document.querySelectorAll("[data-link]").forEach(a => {
    const href = LINKS[a.dataset.link];
    if (href) a.href = href;
  });

  // ---- 3. Lightbox: every image inside a .fig opens full size ----
  const figs = [...document.querySelectorAll(".fig img")];
  if (figs.length) {
    const lb = document.createElement("div");
    lb.className = "lightbox";
    lb.setAttribute("role", "dialog");
    lb.setAttribute("aria-modal", "true");
    lb.setAttribute("aria-label", "Image viewer");
    lb.innerHTML = `
      <button class="lb-close" aria-label="Close">✕</button>
      <button class="lb-prev" aria-label="Previous image">←</button>
      <img alt="">
      <p></p>
      <button class="lb-next" aria-label="Next image">→</button>`;
    document.body.appendChild(lb);
    const lbImg = lb.querySelector("img");
    const lbCap = lb.querySelector("p");
    let i = 0, lastFocus = null;

    const show = n => {
      i = (n + figs.length) % figs.length;
      const img = figs[i];
      lbImg.src = img.currentSrc || img.src;
      lbImg.alt = img.alt;
      const cap = img.closest("figure")?.querySelector("figcaption");
      lbCap.textContent = cap ? cap.textContent : img.alt;
    };
    const open = n => {
      lastFocus = document.activeElement;
      show(n);
      lb.classList.add("is-open");
      document.body.style.overflow = "hidden";
      lb.querySelector(".lb-close").focus();
    };
    const close = () => {
      lb.classList.remove("is-open");
      document.body.style.overflow = "";
      lastFocus?.focus();
    };

    figs.forEach((img, n) => {
      img.tabIndex = 0;
      img.addEventListener("click", () => open(n));
      img.addEventListener("keydown", e => { if (e.key === "Enter" || e.key === " ") { e.preventDefault(); open(n); } });
    });
    lb.querySelector(".lb-close").addEventListener("click", close);
    lb.querySelector(".lb-prev").addEventListener("click", () => show(i - 1));
    lb.querySelector(".lb-next").addEventListener("click", () => show(i + 1));
    lb.addEventListener("click", e => { if (e.target === lb) close(); });
    document.addEventListener("keydown", e => {
      if (!lb.classList.contains("is-open")) return;
      if (e.key === "Escape") close();
      if (e.key === "ArrowLeft") show(i - 1);
      if (e.key === "ArrowRight") show(i + 1);
    });
  }

  // ---- 4. Filters (Projects page) ----
  const filterBar = document.querySelector(".filters");
  if (filterBar) {
    const cards = [...document.querySelectorAll(".card[data-tags]")];
    const groups = [...document.querySelectorAll("[data-group]")];
    const count = document.querySelector(".filter-count");
    const apply = key => {
      let shown = 0;
      cards.forEach(c => {
        const match = key === "all" || c.dataset.tags.split(" ").includes(key);
        c.hidden = !match;
        if (match) shown++;
      });
      groups.forEach(g => { g.hidden = !g.querySelector(".card:not([hidden])"); });
      filterBar.querySelectorAll(".filter").forEach(b => b.setAttribute("aria-pressed", String(b.dataset.filter === key)));
      if (count) count.textContent = `${shown} project${shown === 1 ? "" : "s"}`;
    };
    filterBar.addEventListener("click", e => {
      const b = e.target.closest(".filter");
      if (!b) return;
      apply(b.dataset.filter);
      history.replaceState(null, "", b.dataset.filter === "all" ? location.pathname : `#${b.dataset.filter}`);
    });
    const fromHash = () => {
      const key = location.hash.slice(1);
      apply(filterBar.querySelector(`[data-filter="${key}"]`) ? key : "all");
    };
    fromHash();
    window.addEventListener("hashchange", fromHash);
  }

  // ---- 5. Reveal on scroll ----
  const reveals = document.querySelectorAll(".reveal");
  if ("IntersectionObserver" in window && reveals.length) {
    const io = new IntersectionObserver(entries => {
      entries.forEach(en => { if (en.isIntersecting) { en.target.classList.add("is-visible"); io.unobserve(en.target); } });
    }, { rootMargin: "0px 0px -8% 0px" });
    reveals.forEach(el => io.observe(el));
  } else {
    reveals.forEach(el => el.classList.add("is-visible"));
  }
})();
