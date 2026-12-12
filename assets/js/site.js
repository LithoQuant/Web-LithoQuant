/* LithoQuant website: navigation, reveals, highlights rail, film,
   AI agent conversation, lightbox and team tabs. No dependencies. */
(function () {
  "use strict";

  var reduceMotion = window.matchMedia("(prefers-reduced-motion: reduce)").matches;

  /* ---------- Global navigation (mobile menu) ---------- */
  var gnav = document.getElementById("gnav");
  if (gnav) {
    var toggle = gnav.querySelector(".gnav-toggle");
    toggle.addEventListener("click", function () {
      var open = gnav.classList.toggle("open");
      toggle.setAttribute("aria-expanded", String(open));
    });
    gnav.querySelectorAll(".gnav-links a").forEach(function (a) {
      a.addEventListener("click", function () {
        gnav.classList.remove("open");
        toggle.setAttribute("aria-expanded", "false");
      });
    });
  }

  /* ---------- Reveals ---------- */
  var reveals = document.querySelectorAll(".reveal");
  if ("IntersectionObserver" in window && !reduceMotion) {
    var io = new IntersectionObserver(
      function (entries) {
        entries.forEach(function (e) {
          if (e.isIntersecting) {
            e.target.classList.add("in");
            io.unobserve(e.target);
          }
        });
      },
      { threshold: 0.12, rootMargin: "0px 0px -40px 0px" }
    );
    reveals.forEach(function (el) {
      io.observe(el);
    });
  } else {
    reveals.forEach(function (el) {
      el.classList.add("in");
    });
  }

  /* ---------- Product nav: highlight the section in view ---------- */
  var lnavLinks = document.querySelectorAll(".lnav-links a");
  if (lnavLinks.length && "IntersectionObserver" in window) {
    var byId = {};
    lnavLinks.forEach(function (a) {
      byId[a.getAttribute("href").slice(1)] = a;
    });
    var spy = new IntersectionObserver(
      function (entries) {
        entries.forEach(function (e) {
          var link = byId[e.target.id];
          if (!link) return;
          if (e.isIntersecting) {
            lnavLinks.forEach(function (l) {
              l.classList.remove("is-active");
            });
            link.classList.add("is-active");
          }
        });
      },
      { rootMargin: "-45% 0px -50% 0px" }
    );
    Object.keys(byId).forEach(function (id) {
      var sec = document.getElementById(id);
      if (sec) spy.observe(sec);
    });
  }

  /* ---------- Hero screenshot settles as you scroll ---------- */
  var heroShot = document.getElementById("hero-shot");
  if (heroShot && !reduceMotion) {
    var ticking = false;
    var onScroll = function () {
      if (ticking) return;
      ticking = true;
      requestAnimationFrame(function () {
        var p = Math.min(Math.max(window.scrollY / 600, 0), 1);
        heroShot.style.transform = "scale(" + (1.06 - 0.06 * p).toFixed(4) + ")";
        ticking = false;
      });
    };
    window.addEventListener("scroll", onScroll, { passive: true });
    onScroll();
  }

  /* ---------- Highlights rail ---------- */
  var rail = document.getElementById("rail");
  if (rail) {
    var cards = Array.prototype.slice.call(rail.querySelectorAll(".card"));
    var dotsBox = document.getElementById("rail-dots");
    var prev = document.getElementById("rail-prev");
    var next = document.getElementById("rail-next");
    var dots = cards.map(function (card, i) {
      var b = document.createElement("button");
      b.type = "button";
      b.setAttribute("aria-label", "Highlight " + (i + 1) + " of " + cards.length);
      b.addEventListener("click", function () {
        go(i);
      });
      dotsBox.appendChild(b);
      return b;
    });
    var current = 0;
    function go(i) {
      i = Math.max(0, Math.min(cards.length - 1, i));
      var left = cards[i].offsetLeft - parseFloat(getComputedStyle(rail).paddingLeft);
      rail.scrollTo({ left: left, behavior: reduceMotion ? "auto" : "smooth" });
    }
    function update() {
      var pad = parseFloat(getComputedStyle(rail).paddingLeft);
      var best = 0;
      var bestDist = Infinity;
      cards.forEach(function (c, i) {
        var d = Math.abs(c.offsetLeft - pad - rail.scrollLeft);
        if (d < bestDist) {
          bestDist = d;
          best = i;
        }
      });
      current = best;
      dots.forEach(function (d, i) {
        d.setAttribute("aria-current", String(i === best));
      });
      prev.disabled = rail.scrollLeft < 8;
      next.disabled = rail.scrollLeft + rail.clientWidth >= rail.scrollWidth - 8;
    }
    prev.addEventListener("click", function () {
      go(current - 1);
    });
    next.addEventListener("click", function () {
      go(current + 1);
    });
    rail.addEventListener("scroll", function () {
      window.requestAnimationFrame(update);
    }, { passive: true });
    rail.addEventListener("keydown", function (e) {
      if (e.key === "ArrowRight") {
        e.preventDefault();
        go(current + 1);
      } else if (e.key === "ArrowLeft") {
        e.preventDefault();
        go(current - 1);
      }
    });
    window.addEventListener("resize", update);
    update();
  }

  /* ---------- Films: play while in view, with a pause button ---------- */
  document.querySelectorAll("video[data-film]").forEach(function (video) {
    var btn = video.parentElement.querySelector(".film-toggle");
    if (!btn) return;
    var userPaused = reduceMotion;
    function setState() {
      var paused = video.paused;
      btn.classList.toggle("is-paused", paused);
      btn.setAttribute("aria-label", paused ? "Play film" : "Pause film");
    }
    video.addEventListener("play", setState);
    video.addEventListener("pause", setState);
    video.addEventListener("ended", function () {
      userPaused = true;
      setState();
    });
    btn.addEventListener("click", function () {
      if (video.paused) {
        userPaused = false;
        if (video.ended) video.currentTime = 0;
        video.play();
      } else {
        userPaused = true;
        video.pause();
      }
    });
    if ("IntersectionObserver" in window) {
      new IntersectionObserver(
        function (entries) {
          entries.forEach(function (e) {
            if (e.isIntersecting && !userPaused) {
              var p = video.play();
              if (p && p.catch) p.catch(function () {});
            } else if (!e.isIntersecting) {
              video.pause();
            }
          });
        },
        { threshold: 0.45 }
      ).observe(video);
    }
    setState();
  });

  /* ---------- AI agent conversation ---------- */
  var chatLog = document.getElementById("chat-log");
  if (chatLog) {
    var scripts = {
      pick: [
        { who: "user", html: "Vshale from GR on WELLGOOD-1, zone by zone on the Formation Tops. I want to pick the shale lines myself." },
        {
          who: "agent",
          html:
            "LithoQuant worked out these lines from each zone's own GR P5/P95. Nothing is stored yet." +
            "<table><tr><th>Zone</th><th>Top</th><th>Base</th><th>Clean</th><th>Shale</th></tr>" +
            "<tr><td>UPP-SS</td><td>1525 m</td><td>1580 m</td><td>15.86</td><td>95.45</td></tr>" +
            "<tr><td>MID-SS</td><td>1580 m</td><td>1649 m</td><td>15.78</td><td>87.72</td></tr>" +
            "<tr><td>LOW-SS</td><td>1649 m</td><td>1676 m</td><td>21.12</td><td>83.68</td></tr></table>" +
            "I have opened the GR histogram in your LithoQuant window so you can drag them."
        },
        { who: "event", html: "In LithoQuant: you move the MID-SS shale line from 87.72 to 78.7 and press Send to agent." },
        { who: "agent", html: "Got your pick. LithoQuant now shows the whole calculation with your line, every value marked with where it came from. Please confirm it in the LithoQuant window." },
        { who: "event", html: "In LithoQuant: you choose Confirm these values." },
        { who: "agent", html: "Stored <b>Vsh_Linear</b> in set Vshale (v/v). Your MID-SS lines are saved with the well, so the next run starts from them. Your project file is untouched: when you want the result on disk, I write it to a new working copy beside your project." }
      ],
      plan: [
        { who: "user", html: "Vshale from GR, porosity, water saturation and net pay on SYN-1 and SYN-2." },
        {
          who: "agent",
          html:
            "LithoQuant filled in every value you did not give, well by well, and ran the plan as a preview:" +
            "<pre>Step 2: phi.nd (asked as 'porosity')\n  matrix = Sandstone  [estimated from the logs,\n    medium confidence: median PEF 1.90 b/e over\n    the clean levels is nearest quartz]\n\nStep 3: sw.archie (asked as 'sw')\n  why: median Vsh 0.068 over the more porous\n    half of the levels is &le; 0.1: clean, Archie\n  rw = SYN-1 0.08236; SYN-2 0.1014\n    [P10 of Rwa over 697 clean porous levels]</pre>" +
            "Two questions before it runs: was the mud fresh or salt-saturated, and do you have Rw from a water sample, the SP or a Pickett plot?"
        },
        { who: "user", html: "Fresh mud. No measured Rw, use the estimate." },
        { who: "event", html: "In LithoQuant: Run this plan now? You choose Run the plan." },
        { who: "agent", html: "Done on both wells, and each well's curves matched the preview you saw. Want me to save it as a workflow called Quick look, so you can replay it on the rest of the field?" }
      ]
    };
    var timers = [];
    var active = "pick";
    function clear() {
      timers.forEach(clearTimeout);
      timers = [];
      chatLog.innerHTML = "";
    }
    function add(item) {
      var el = document.createElement("div");
      el.className = "msg msg-" + item.who;
      el.innerHTML =
        (item.who === "agent" ? '<span class="msg-who">AI assistant</span>' : "") + item.html;
      chatLog.appendChild(el);
      requestAnimationFrame(function () {
        el.classList.add("in");
      });
      chatLog.scrollTop = chatLog.scrollHeight;
    }
    function play(name) {
      clear();
      active = name;
      var list = scripts[name];
      if (reduceMotion) {
        list.forEach(add);
        return;
      }
      var t = 300;
      list.forEach(function (item) {
        if (item.who === "agent") {
          timers.push(
            setTimeout(function () {
              var typing = document.createElement("div");
              typing.className = "typing";
              typing.setAttribute("aria-hidden", "true");
              typing.innerHTML = "<span></span><span></span><span></span>";
              chatLog.appendChild(typing);
              chatLog.scrollTop = chatLog.scrollHeight;
            }, t)
          );
          t += 1100;
        }
        timers.push(
          setTimeout(function () {
            var typing = chatLog.querySelector(".typing");
            if (typing) typing.remove();
            add(item);
          }, t)
        );
        t += item.who === "agent" ? 2300 : 1400;
      });
    }
    var tabs = document.querySelectorAll(".chat .segmented button");
    tabs.forEach(function (b) {
      b.addEventListener("click", function () {
        tabs.forEach(function (x) {
          x.setAttribute("aria-selected", String(x === b));
        });
        play(b.dataset.script);
      });
    });
    var replay = document.getElementById("chat-replay");
    if (replay) {
      replay.addEventListener("click", function () {
        play(active);
      });
    }
    var started = false;
    if ("IntersectionObserver" in window) {
      new IntersectionObserver(
        function (entries, obs) {
          entries.forEach(function (e) {
            if (e.isIntersecting && !started) {
              started = true;
              play(active);
              obs.disconnect();
            }
          });
        },
        { threshold: 0.35 }
      ).observe(chatLog);
    } else {
      play(active);
    }
  }

  /* ---------- Lightbox ---------- */
  var lightbox = document.getElementById("lightbox");
  if (lightbox) {
    var lbImg = lightbox.querySelector("img");
    var lbClose = lightbox.querySelector(".lightbox-close");
    var last = null;
    function openLb(src, alt, trigger) {
      last = trigger;
      lbImg.src = src;
      lbImg.alt = alt || "";
      lightbox.classList.add("open");
      lightbox.setAttribute("aria-hidden", "false");
      document.body.style.overflow = "hidden";
      lbClose.focus();
    }
    window.lqOpenLightbox = openLb;
    function closeLb() {
      lightbox.classList.remove("open");
      lightbox.setAttribute("aria-hidden", "true");
      document.body.style.overflow = "";
      if (last) last.focus();
    }
    document.querySelectorAll("[data-zoom]").forEach(function (el) {
      var img = el.tagName === "IMG" ? el : el.querySelector("img");
      el.style.cursor = "zoom-in";
      if (!el.hasAttribute("tabindex")) el.setAttribute("tabindex", "0");
      el.setAttribute("role", "button");
      var open = function () {
        openLb(img.currentSrc || img.src, img.alt, el);
      };
      el.addEventListener("click", open);
      el.addEventListener("keydown", function (e) {
        if (e.key === "Enter" || e.key === " ") {
          e.preventDefault();
          open();
        }
      });
    });
    lbClose.addEventListener("click", closeLb);
    lightbox.addEventListener("click", function (e) {
      if (e.target === lightbox) closeLb();
    });
    document.addEventListener("keydown", function (e) {
      if (e.key === "Escape" && lightbox.classList.contains("open")) closeLb();
    });
  }

  /* ---------- Team tabs ---------- */
  var seg = document.querySelectorAll(".seg-light [role='tab']");
  if (seg.length) {
    seg.forEach(function (b) {
      b.addEventListener("click", function () {
        seg.forEach(function (x) {
          var on = x === b;
          x.setAttribute("aria-selected", String(on));
          var panel = document.getElementById(x.getAttribute("aria-controls"));
          if (panel) panel.hidden = !on;
        });
      });
    });
  }
  /* ---------- Galleries: screens of one module, one at a time ---------- */
  document.querySelectorAll("[data-gallery]").forEach(function (g, gi) {
    var slides = [].slice.call(g.querySelectorAll(".gallery-slide"));
    if (!slides.length) return;
    var caption = g.querySelector(".gallery-caption");
    var tablist = g.querySelector(".gallery-tabs");
    var toggle = g.querySelector(".gallery-toggle");
    var time = 5200;
    var idx = 0;
    var timer = null;
    var playing = !reduceMotion;
    var visible = false;
    g.style.setProperty("--gallery-time", time + "ms");

    var tabs = slides.map(function (slide, i) {
      slide.id = slide.id || "g" + gi + "-s" + i;
      var b = document.createElement("button");
      b.type = "button";
      b.className = "gallery-tab";
      b.setAttribute("role", "tab");
      b.setAttribute("aria-controls", slide.id);
      b.textContent = slide.getAttribute("data-label");
      b.addEventListener("click", function () {
        go(i);
      });
      tablist.appendChild(b);
      return b;
    });

    function load(i) {
      var img = slides[(i + slides.length) % slides.length].querySelector("img");
      if (img && img.getAttribute("data-src") && !img.getAttribute("src")) {
        img.src = img.getAttribute("data-src");
      }
    }

    function restartProgress() {
      g.classList.remove("is-playing");
      void g.offsetWidth;
      if (playing && visible) g.classList.add("is-playing");
    }

    function schedule() {
      clearTimeout(timer);
      restartProgress();
      if (playing && visible) {
        timer = setTimeout(function () {
          go(idx + 1, true);
        }, time);
      }
    }

    function go(i, auto) {
      idx = (i + slides.length) % slides.length;
      load(idx);
      load(idx + 1);
      slides.forEach(function (slide, k) {
        var on = k === idx;
        slide.classList.toggle("is-active", on);
        slide.setAttribute("aria-hidden", on ? "false" : "true");
        tabs[k].setAttribute("aria-selected", on ? "true" : "false");
        tabs[k].tabIndex = on ? 0 : -1;
      });
      var fig = slides[idx].querySelector("figcaption");
      caption.setAttribute("aria-live", playing ? "off" : "polite");
      caption.innerHTML = fig ? fig.innerHTML : "";
      var tab = tabs[idx];
      var left = tab.offsetLeft - tablist.offsetLeft;
      if (left < tablist.scrollLeft || left + tab.offsetWidth > tablist.scrollLeft + tablist.clientWidth) {
        tablist.scrollTo({ left: left - 24, behavior: auto || reduceMotion ? "auto" : "smooth" });
      }
      schedule();
    }

    tablist.addEventListener("keydown", function (e) {
      var d = e.key === "ArrowRight" ? 1 : e.key === "ArrowLeft" ? -1 : 0;
      if (e.key === "Home") d = -idx;
      if (e.key === "End") d = slides.length - 1 - idx;
      if (!d) return;
      e.preventDefault();
      go(idx + d);
      tabs[idx].focus();
    });
    var prev = g.querySelector("[data-prev]");
    var next = g.querySelector("[data-next]");
    if (prev) prev.addEventListener("click", function () { go(idx - 1); });
    if (next) next.addEventListener("click", function () { go(idx + 1); });

    function setToggle() {
      if (!toggle) return;
      toggle.classList.toggle("is-paused", !playing);
      toggle.setAttribute("aria-label", playing ? "Pause slideshow" : "Play slideshow");
    }
    if (toggle) {
      toggle.addEventListener("click", function () {
        playing = !playing;
        setToggle();
        caption.setAttribute("aria-live", playing ? "off" : "polite");
        schedule();
      });
    }

    slides.forEach(function (slide) {
      var img = slide.querySelector("img");
      img.addEventListener("click", function () {
        if (window.lqOpenLightbox) window.lqOpenLightbox(img.currentSrc || img.src, img.alt, tabs[idx]);
      });
    });

    if ("IntersectionObserver" in window) {
      new IntersectionObserver(
        function (entries) {
          entries.forEach(function (e) {
            visible = e.isIntersecting;
            if (visible) load(idx + 1);
            schedule();
          });
        },
        { threshold: 0.35 }
      ).observe(g.querySelector(".gallery-stage"));
    }
    document.addEventListener("visibilitychange", function () {
      visible = !document.hidden && visible;
      schedule();
    });

    setToggle();
    go(0, true);
  });

})();
