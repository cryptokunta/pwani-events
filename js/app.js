(function () {
  "use strict";

  var data = window.PAWNEE;
  if (!data) {
    return;
  }

  var MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"];
  var DAYS = ["Sun", "Mon", "Tue", "Wed", "Thu", "Fri", "Sat"];

  function $(sel, root) {
    return (root || document).querySelector(sel);
  }

  function formatDay(iso) {
    var parts = iso.split("-").map(Number);
    var d = new Date(parts[0], parts[1] - 1, parts[2]);
    return DAYS[d.getDay()] + " " + d.getDate() + " " + MONTHS[d.getMonth()];
  }

  function escapeHtml(str) {
    return String(str)
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;");
  }

  function byDate(a, b) {
    if (a.date < b.date) return -1;
    if (a.date > b.date) return 1;
    return a.name.localeCompare(b.name);
  }

  function eventsFor(categoryId) {
    return data.events.filter(function (e) { return e.category === categoryId; }).sort(byDate);
  }

  function groupByDate(events) {
    var groups = [];
    var map = {};
    events.forEach(function (ev) {
      if (!map[ev.date]) {
        map[ev.date] = { date: ev.date, events: [] };
        groups.push(map[ev.date]);
      }
      map[ev.date].events.push(ev);
    });
    return groups;
  }

  function cardHtml(ev) {
    var badge = ev.placeholder
      ? '<span class="badge">Placeholder</span>'
      : "";
    return (
      '<li class="card">' +
        '<button type="button" class="flyer-btn" data-event-id="' + escapeHtml(ev.id) + '"' +
        ' aria-label="Enlarge flyer: ' + escapeHtml(ev.name) + ' at ' + escapeHtml(ev.venue) + '">' +
          '<img src="' + escapeHtml(ev.flyer) + '" alt="' + escapeHtml(ev.alt || ev.name) + '" width="600" height="800" loading="lazy">' +
        "</button>" +
        '<p class="card-name">' + escapeHtml(ev.name) + badge + "</p>" +
        '<p class="card-venue">' + escapeHtml(ev.venue) + "</p>" +
      "</li>"
    );
  }

  function renderNav() {
    var nav = $("#category-nav");
    var bits = ['<a href="#events" class="nav-pill is-active" data-filter="all">All</a>'];
    data.categories.forEach(function (cat) {
      bits.push(
        '<a href="#' + escapeHtml(cat.id) + '" class="nav-pill" data-filter="' +
          escapeHtml(cat.id) + '">' + escapeHtml(cat.label) + "</a>"
      );
    });
    nav.innerHTML = bits.join("");
  }

  function renderEvents() {
    var main = $("#events");
    var html = [];
    data.categories.forEach(function (cat) {
      var list = eventsFor(cat.id);
      html.push('<section class="category" id="' + escapeHtml(cat.id) + '" data-category="' + escapeHtml(cat.id) + '">');
      html.push("<h2>" + escapeHtml(cat.label) + "</h2>");
      if (!list.length) {
        html.push('<p class="empty">No events listed in this category this week.</p>');
      } else {
        groupByDate(list).forEach(function (group) {
          html.push('<div class="day-block">');
          html.push('<h3 class="day-heading">' + escapeHtml(formatDay(group.date)) + "</h3>");
          html.push('<ul class="flyer-grid">');
          group.events.forEach(function (ev) {
            html.push(cardHtml(ev));
          });
          html.push("</ul></div>");
        });
      }
      html.push("</section>");
    });
    main.innerHTML = html.join("");
  }

  function fillChrome() {
    var cityEls = document.querySelectorAll("[data-city]");
    cityEls.forEach(function (el) {
      el.textContent = data.city;
    });
    var weekEls = document.querySelectorAll("[data-week]");
    weekEls.forEach(function (el) {
      el.textContent = data.weekLabel;
    });
    var title = "This week in " + data.city + " — " + data.weekLabel;
    document.title = title + " · social events";
    var ogTitle = $('meta[property="og:title"]');
    if (ogTitle) ogTitle.setAttribute("content", title);
    var submit = $("#submit-link");
    if (submit) submit.setAttribute("href", data.submitMailto);
  }

  var activeFilter = "all";

  function applyFilter(id) {
    activeFilter = id || "all";
    document.querySelectorAll(".category").forEach(function (section) {
      var show = activeFilter === "all" || section.getAttribute("data-category") === activeFilter;
      section.hidden = !show;
    });
    document.querySelectorAll(".nav-pill").forEach(function (pill) {
      var on = pill.getAttribute("data-filter") === activeFilter;
      pill.classList.toggle("is-active", on);
      if (on) pill.setAttribute("aria-current", "true");
      else pill.removeAttribute("aria-current");
    });
  }

  function findEvent(id) {
    for (var i = 0; i < data.events.length; i++) {
      if (data.events[i].id === id) return data.events[i];
    }
    return null;
  }

  var lastFocus = null;

  function openLightbox(ev) {
    var dialog = $("#lightbox");
    var img = $("#lightbox-image");
    var heading = $("#lightbox-title");
    var venue = $("#lightbox-venue");
    lastFocus = document.activeElement;
    img.src = ev.flyer;
    img.alt = ev.alt || ev.name;
    heading.textContent = ev.name;
    venue.textContent = ev.venue + " · " + formatDay(ev.date);
    if (typeof dialog.showModal === "function") {
      dialog.showModal();
    } else {
      dialog.setAttribute("open", "");
    }
    $("#lightbox-close").focus();
  }

  function closeLightbox() {
    var dialog = $("#lightbox");
    var img = $("#lightbox-image");
    if (typeof dialog.close === "function" && dialog.open) {
      dialog.close();
    } else {
      dialog.removeAttribute("open");
    }
    img.removeAttribute("src");
    if (lastFocus && typeof lastFocus.focus === "function") {
      lastFocus.focus();
    }
  }

  function bind() {
    $("#category-nav").addEventListener("click", function (e) {
      var pill = e.target.closest("[data-filter]");
      if (!pill) return;
      var id = pill.getAttribute("data-filter");
      if (id !== "all") {
        /* Let the hash jump happen, then filter. */
        applyFilter(id);
      } else {
        e.preventDefault();
        applyFilter("all");
        $("#events").scrollIntoView({ behavior: "smooth", block: "start" });
        if (history.replaceState) history.replaceState(null, "", location.pathname + location.search);
      }
    });

    $("#events").addEventListener("click", function (e) {
      var btn = e.target.closest("[data-event-id]");
      if (!btn) return;
      var ev = findEvent(btn.getAttribute("data-event-id"));
      if (ev) openLightbox(ev);
    });

    var dialog = $("#lightbox");
    $("#lightbox-close").addEventListener("click", closeLightbox);

    dialog.addEventListener("click", function (e) {
      if (e.target === dialog) closeLightbox();
    });

    dialog.addEventListener("cancel", function (e) {
      e.preventDefault();
      closeLightbox();
    });

    document.addEventListener("keydown", function (e) {
      if (e.key === "Escape" && dialog.open) {
        closeLightbox();
      }
    });
  }

  fillChrome();
  renderNav();
  renderEvents();
  bind();

  if (location.hash) {
    var hash = location.hash.slice(1);
    var known = data.categories.some(function (c) { return c.id === hash; });
    if (known) applyFilter(hash);
  }
})();
