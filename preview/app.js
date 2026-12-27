(function () {
  "use strict";

  /* 1. Sticky header state + Floating Back-to-Top + Scroll-spy */
  const headerWrap = document.querySelector(".site-header-wrap");
  const backToTop = document.getElementById("back-to-top");
  const navLinks = Array.from(document.querySelectorAll('.section-links a[href^="#"]'));
  const observedSections = navLinks
    .map((link) => {
      const id = link.getAttribute("href").slice(1);
      const section = document.getElementById(id);
      return section ? { id, link, section } : null;
    })
    .filter(Boolean);

  function updateScrollUI() {
    const y = window.scrollY || window.pageYOffset || 0;

    if (headerWrap) {
      headerWrap.classList.toggle("is-scrolled", y > 12);
    }

    if (backToTop) {
      backToTop.classList.toggle("is-visible", y > 340);
    }

    if (observedSections.length > 0) {
      const marker = y + 140;
      let activeId = null;
      observedSections.forEach((item) => {
        if (item.section.offsetTop <= marker) {
          activeId = item.id;
        }
      });

      const nearBottom =
        window.innerHeight + y >= document.documentElement.scrollHeight - 40;
      if (nearBottom) {
        activeId = observedSections[observedSections.length - 1].id;
      }

      observedSections.forEach((item) => {
        const isCurrent = item.id === activeId;
        item.link.classList.toggle("is-active", isCurrent);
        if (isCurrent) {
          item.link.setAttribute("aria-current", "location");
        } else {
          item.link.removeAttribute("aria-current");
        }
      });
    }
  }

  window.addEventListener("scroll", updateScrollUI, { passive: true });
  window.addEventListener("resize", updateScrollUI, { passive: true });
  updateScrollUI();

  /* Use the same tab-to-panel relationship for keyboard and pointer controls. */
  const tabs = Array.from(document.querySelectorAll('[role="tab"]'));

  function clearHighlights() {
    document.querySelector(".quote-card.is-highlighted")?.classList.remove("is-highlighted");
    document.querySelector(".cite-chip.is-active")?.classList.remove("is-active");
  }

  function activateCase(selected) {
    for (const tab of tabs) {
      const active = tab === selected;
      tab.setAttribute("aria-selected", String(active));
      tab.tabIndex = active ? 0 : -1;
      document.getElementById(tab.getAttribute("aria-controls")).hidden = !active;
    }
    clearHighlights();
  }

  tabs.forEach((tab, index) => {
    tab.addEventListener("click", () => activateCase(tab));
    tab.addEventListener("keydown", (event) => {
      const targets = {
        ArrowLeft: (index + tabs.length - 1) % tabs.length,
        ArrowRight: (index + 1) % tabs.length,
        Home: 0,
        End: tabs.length - 1,
      };
      if (!Object.hasOwn(targets, event.key)) return;
      event.preventDefault();
      const next = tabs[targets[event.key]];
      activateCase(next);
      next.focus();
    });
  });

  for (const chip of document.querySelectorAll(".cite-chip")) {
    const quote = document.getElementById(chip.getAttribute("aria-controls"));
    chip.setAttribute("aria-describedby", quote.id);
    chip.addEventListener("click", () => {
      clearHighlights();
      chip.classList.add("is-active");
      quote.classList.add("is-highlighted");
      quote.scrollIntoView({ block: "nearest" });
    });
  }
})();

(function () {
  "use strict";
  const video = document.getElementById("walkthrough-video");
  if (!video) return;
  const captions = document.getElementById("walkthrough-caption");
  const button = document.getElementById("walkthrough-cc");
  const trackElement = video.querySelector("track");
  const track = trackElement.track;
  let enabled = true;
  function render() {
    captions.textContent = enabled ? Array.from(track.activeCues || [], cue => cue.text.replace(/\n/g, " ")).join(" ") : "";
  }
  function sync() {
    const fullscreen = document.fullscreenElement === video || video.webkitDisplayingFullscreen;
    track.mode = enabled ? (fullscreen ? "showing" : "hidden") : "disabled";
    render();
  }
  track.addEventListener("cuechange", render);
  trackElement.addEventListener("load", sync);
  video.addEventListener("loadedmetadata", sync);
  document.addEventListener("fullscreenchange", sync);
  video.addEventListener("webkitbeginfullscreen", () => { if (enabled) track.mode = "showing"; });
  video.addEventListener("webkitendfullscreen", sync);
  button.addEventListener("click", () => {
    enabled = !enabled;
    button.setAttribute("aria-pressed", String(enabled));
    button.textContent = enabled ? button.dataset.on : button.dataset.off;
    sync();
  });
  for (const chapter of document.querySelectorAll("[data-video-time]")) {
    chapter.addEventListener("click", () => {
      const jump = () => { video.currentTime = Number(chapter.dataset.videoTime); };
      if (video.readyState >= 1) jump();
      else video.addEventListener("loadedmetadata", jump, { once: true });
      video.play().catch(() => { captions.textContent = "Press Play to start the video."; });
    });
  }
  sync();
})();
