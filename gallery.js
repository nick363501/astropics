(() => {
  const gallery = document.getElementById("gallery");
  const status = document.getElementById("status");
  const lightbox = document.getElementById("lightbox");
  const lbImage = lightbox.querySelector(".lb-image");
  const lbTitle = lightbox.querySelector(".lb-title");
  const lbDesc = lightbox.querySelector(".lb-desc");
  let photos = [];
  let current = 0;

  document.getElementById("year").textContent = new Date().getFullYear();

  // ---- Copy deterrents --------------------------------------------------
  // These stop casual saving (right-click, drag, Ctrl+S, Ctrl+P, view source).
  // No website can stop screenshots; the watermark covers that case.
  document.addEventListener("contextmenu", (e) => e.preventDefault());
  document.addEventListener("dragstart", (e) => e.preventDefault());
  document.addEventListener("copy", (e) => e.preventDefault());
  document.addEventListener("keydown", (e) => {
    const k = e.key.toLowerCase();
    const mod = e.ctrlKey || e.metaKey;
    if ((mod && ["s", "p", "u", "c"].includes(k)) ||
        (mod && e.shiftKey && ["i", "j", "c"].includes(k)) ||
        k === "f12" || k === "printscreen") {
      e.preventDefault();
    }
  });
  window.addEventListener("beforeprint", () => { lightbox.hidden = true; });

  // ---- Gallery -----------------------------------------------------------
  const cssUrl = (path) => `url("${encodeURI(path)}")`;

  function render() {
    gallery.innerHTML = "";
    photos.forEach((p, i) => {
      const card = document.createElement("div");
      card.className = "card";
      card.tabIndex = 0;
      card.setAttribute("role", "button");
      card.setAttribute("aria-label", p.title);

      const thumb = document.createElement("div");
      thumb.className = "thumb protected";
      thumb.style.backgroundImage = cssUrl(`photos/thumbs/${p.file}`);

      const caption = document.createElement("div");
      caption.className = "caption";
      caption.textContent = p.title;

      card.append(thumb, caption);
      card.addEventListener("click", () => open(i));
      card.addEventListener("keydown", (e) => {
        if (e.key === "Enter" || e.key === " ") { e.preventDefault(); open(i); }
      });
      gallery.append(card);
    });
  }

  function show(i) {
    current = (i + photos.length) % photos.length;
    const p = photos[current];
    lbImage.style.backgroundImage = cssUrl(`photos/${p.file}`);
    lbTitle.textContent = p.title;
    lbDesc.textContent = p.description || "";
  }

  function open(i) {
    show(i);
    lightbox.hidden = false;
    document.body.style.overflow = "hidden";
    lightbox.querySelector(".lb-close").focus();
  }

  function close() {
    lightbox.hidden = true;
    document.body.style.overflow = "";
    lbImage.style.backgroundImage = "";
  }

  lightbox.querySelector(".lb-close").addEventListener("click", close);
  lightbox.querySelector(".lb-prev").addEventListener("click", () => show(current - 1));
  lightbox.querySelector(".lb-next").addEventListener("click", () => show(current + 1));
  lightbox.addEventListener("click", (e) => { if (e.target === lightbox) close(); });
  document.addEventListener("keydown", (e) => {
    if (lightbox.hidden) return;
    if (e.key === "Escape") close();
    else if (e.key === "ArrowLeft") show(current - 1);
    else if (e.key === "ArrowRight") show(current + 1);
  });

  // Swipe on phones/tablets.
  let touchX = null;
  lightbox.addEventListener("touchstart", (e) => { touchX = e.touches[0].clientX; }, { passive: true });
  lightbox.addEventListener("touchend", (e) => {
    if (touchX === null) return;
    const dx = e.changedTouches[0].clientX - touchX;
    if (Math.abs(dx) > 50) show(current + (dx < 0 ? 1 : -1));
    touchX = null;
  });

  fetch("photos.json", { cache: "no-cache" })
    .then((r) => r.ok ? r.json() : Promise.reject(r.status))
    .then((data) => {
      // Newest first.
      photos = data.slice().sort((a, b) => (b.added || "").localeCompare(a.added || ""));
      status.hidden = photos.length > 0;
      status.textContent = "No photos yet.";
      render();
    })
    .catch(() => {
      status.textContent = "Could not load the gallery. (If you opened index.html directly, run a local server: python -m http.server)";
    });
})();
