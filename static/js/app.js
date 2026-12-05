(() => {
  "use strict";
  const $ = (id) => document.getElementById(id);
  const API_BASE = "/api";
  const TOKEN_KEY = "verifyonce_access_token";
  const NAME_KEY = "verifyonce_citizen_name";
  const getToken = () => sessionStorage.getItem(TOKEN_KEY);

  function notice(element, message, kind = "error") {
    if (!element) return;
    element.textContent = message;
    element.className = `notice show ${kind}`;
  }
  function clearNotice(element) {
    if (element) { element.textContent = ""; element.className = "notice"; }
  }
  async function api(path, options = {}) {
    const headers = { ...(options.headers || {}) };
    if (options.body && !(options.body instanceof FormData)) headers["Content-Type"] = "application/json";
    if (getToken()) headers.Authorization = `Bearer ${getToken()}`;
    let response;
    try {
      response = await fetch(`${API_BASE}${path}`, { ...options, headers });
    } catch (_error) {
      throw new Error("Cannot reach the VerifyOnce server. Check that the Flask app is running.");
    }
    const payload = await response.json().catch(() => ({}));
    if (!response.ok) {
      const message = payload?.error?.message || payload?.message || `Request failed (${response.status}).`;
      throw new Error(message);
    }
    return payload;
  }
  function setBusy(button, busy, label) {
    if (!button) return;
    button.disabled = busy;
    if (busy) { button.dataset.originalLabel = button.innerHTML; button.textContent = label || "Please wait…"; }
    else if (button.dataset.originalLabel) { button.innerHTML = button.dataset.originalLabel; delete button.dataset.originalLabel; }
  }
  function requireSession() {
    if (!getToken()) { window.location.replace("/login"); return false; }
    return true;
  }
  function signOut() {
    sessionStorage.removeItem(TOKEN_KEY);
    sessionStorage.removeItem(NAME_KEY);
    window.location.assign("/");
  }

  const registerForm = $("registerForm");
  if (registerForm) {
    let otpStep = false;
    let identity = "";
    registerForm.addEventListener("submit", async (event) => {
      event.preventDefault();
      const formNotice = $("formNotice");
      clearNotice(formNotice);
      if (!registerForm.reportValidity()) return;
      const button = $("registerSubmit");
      setBusy(button, true, otpStep ? "Verifying…" : "Creating account…");
      try {
        if (!otpStep) {
          const body = {
            full_name: $("fullName").value.trim(),
            email: $("email").value.trim(),
            mobile: $("mobile").value.trim(),
            password: $("newPassword").value
          };
          const result = await api("/auth/register", { method: "POST", body: JSON.stringify(body) });
          identity = body.email;
          otpStep = true;
          ["fullName", "email", "mobile", "newPassword"].forEach(id => { $(id).readOnly = true; });
          $("passwordField").hidden = true;
          $("otpField").hidden = false;
          $("otp").required = true;
          $("registerTitle").textContent = "Verify your account";
          $("registerSubtitle").textContent = "Enter the simulated one-time password returned by the demo backend.";
          button.innerHTML = 'Verify OTP <span>↗</span>';
          const otpMessage = result.demo_otp
            ? `Demo OTP: ${result.demo_otp}. This code is shown only because the server is in demo mode.`
            : "A demo OTP was issued. Check the backend's configured delivery/log output.";
          notice(formNotice, `${result.message || "Registration started."} ${otpMessage}`, "success");
          $("otp").focus();
        } else {
          const result = await api("/auth/otp/verify", {
            method: "POST",
            body: JSON.stringify({ identity, otp: $("otp").value.trim() })
          });
          if (!result.access_token) throw new Error("The server did not return an access token.");
          sessionStorage.setItem(TOKEN_KEY, result.access_token);
          sessionStorage.setItem(NAME_KEY, result.citizen?.full_name || "");
          window.location.assign("/dashboard");
        }
      } catch (error) {
        notice(formNotice, error.message);
      } finally {
        setBusy(button, false);
      }
    });
  }

  const loginForm = $("loginForm");
  if (loginForm) {
    loginForm.addEventListener("submit", async (event) => {
      event.preventDefault();
      const formNotice = $("formNotice");
      clearNotice(formNotice);
      if (!loginForm.reportValidity()) return;
      const button = loginForm.querySelector('button[type="submit"]');
      setBusy(button, true, "Signing in…");
      try {
        const result = await api("/auth/login", {
          method: "POST",
          body: JSON.stringify({ identity: $("identity").value.trim(), password: $("password").value })
        });
        if (!result.access_token) throw new Error("The server did not return an access token.");
        sessionStorage.setItem(TOKEN_KEY, result.access_token);
        sessionStorage.setItem(NAME_KEY, result.citizen?.full_name || "");
        window.location.assign("/dashboard");
      } catch (error) {
        notice(formNotice, error.message);
      } finally {
        setBusy(button, false);
      }
    });
  }

  const logout = $("logoutBtn");
  if (logout) logout.addEventListener("click", signOut);

  function renderApplicationItems(container, items, moduleStatus, message) {
    if (!container) return;
    if (moduleStatus === "pending_integration") {
      container.innerHTML = `<span>◷</span><b>Application module pending</b><p>${escapeHTML(message || "The backend has not connected application records yet.")}</p>`;
      return;
    }
    if (!Array.isArray(items) || items.length === 0) {
      container.innerHTML = `<span>▣</span><b>No application records returned</b><p>When you create a demo application, its status will appear here.</p>`;
      return;
    }
    container.innerHTML = items.map(item => `
      <article class="application-item">
        <div><b>${escapeHTML(item.scheme_name || item.title || "Application")}</b>
        <small>${escapeHTML(item.application_number || item.id || "Reference pending")}</small></div>
        <span class="state-tag">${escapeHTML(String(item.status || "STATUS UNKNOWN").replaceAll("_", " ").toUpperCase())}</span>
      </article>`).join("");
  }
  function escapeHTML(value) {
    return String(value ?? "").replace(/[&<>"']/g, char => ({
      "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;"
    })[char]);
  }

  if (document.querySelector("[data-auth-page='citizen']") || $("welcomeName")) {
    if (requireSession()) {
      (async () => {
        const dashboardNotice = $("dashboardNotice");
        try {
          const profileResponse = await api("/citizens/me");
          const citizen = profileResponse.citizen || {};
          const fullName = citizen.full_name || "Citizen";
          if ($("welcomeName")) $("welcomeName").textContent = `Welcome, ${fullName}`;
          if ($("profileName")) $("profileName").textContent = fullName;
          if ($("profileContact")) $("profileContact").textContent = [citizen.email, citizen.mobile].filter(Boolean).join(" · ") || "Contact details unavailable";
          if ($("headerName")) $("headerName").textContent = fullName;
          if ($("avatar")) $("avatar").textContent = fullName.split(/\s+/).slice(0, 2).map(part => part[0]).join("").toUpperCase();
          if ($("citizenId")) $("citizenId").textContent = citizen.citizen_id || "Not issued";
          if ($("profileStatus")) $("profileStatus").textContent = citizen.is_verified ? "Verified (demo)" : "Incomplete";
          if ($("verificationBadge")) $("verificationBadge").textContent = citizen.is_verified ? "DEMO CONTACT VERIFIED" : "NOT VERIFIED";
          if ($("profileContact") && !citizen.is_verified) $("profileContact").textContent += " · Verification pending";
        } catch (error) {
          sessionStorage.removeItem(TOKEN_KEY);
          sessionStorage.removeItem(NAME_KEY);
          window.location.replace("/login");
          return;
        }

        const documentList = $("documentList");
        const applicationList = $("applicationList");
        if (documentList || $("documentCount")) {
          try {
            const result = await api("/documents");
            const pending = result.module_status === "pending_integration";
            if ($("documentCount")) $("documentCount").textContent = pending ? "Pending" : String((result.items || []).length);
            if ($("documentState")) $("documentState").textContent = pending ? "Database/storage integration pending" : "Records returned by backend";
            if ($("documentModuleStatus")) $("documentModuleStatus").textContent = pending ? "PENDING INTEGRATION" : "CONNECTED";
            if (documentList) {
              if (pending) documentList.innerHTML = `<span>◷</span><b>Document module pending</b><p>${escapeHTML(result.message || "Document records are not available yet.")}</p>`;
              else if (!result.items?.length) documentList.innerHTML = `<span>▤</span><b>No documents found</b><p>No document records were returned for this account.</p>`;
              else documentList.innerHTML = result.items.map(doc => `<div class="application-item"><div><b>${escapeHTML(doc.filename || doc.name || "Document")}</b><small>${escapeHTML(doc.status || "Status unavailable")}</small></div></div>`).join("");
            }
          } catch (error) {
            if ($("documentCount")) $("documentCount").textContent = "Unavailable";
            if ($("documentState")) $("documentState").textContent = error.message;
            if (documentList) documentList.innerHTML = `<div class="empty-state"><b>Could not load documents</b><p>${escapeHTML(error.message)}</p></div>`;
          }
        }
        if (applicationList || $("applicationCount")) {
          try {
            const result = await api("/applications");
            const pending = result.module_status === "pending_integration";
            if ($("applicationCount")) $("applicationCount").textContent = pending ? "Pending" : String((result.items || []).length);
            if ($("applicationState")) $("applicationState").textContent = pending ? "Database/automation integration pending" : "Records returned by backend";
            if ($("applicationModuleStatus")) $("applicationModuleStatus").textContent = pending ? "PENDING INTEGRATION" : "CONNECTED";
            renderApplicationItems(applicationList, result.items, result.module_status, result.message);
          } catch (error) {
            if ($("applicationCount")) $("applicationCount").textContent = "Unavailable";
            if (applicationList) applicationList.innerHTML = `<div class="empty-state"><b>Could not load applications</b><p>${escapeHTML(error.message)}</p></div>`;
          }
        }
      })();
    }
  }

  const documentFile = $("documentFile");
  if (documentFile) {
    documentFile.addEventListener("change", () => {
      const selected = $("selectedFile");
      const file = documentFile.files && documentFile.files[0];
      if (!selected) return;
      if (!file) { selected.textContent = "No file selected · Upload is not enabled"; return; }
      const size = file.size < 1024 * 1024
        ? `${(file.size / 1024).toFixed(1)} KB`
        : `${(file.size / (1024 * 1024)).toFixed(2)} MB`;
      selected.textContent = `${file.name} · ${size} · Selected locally only — not uploaded`;
    });
  }

  const modal = $("schemeModal");
  if (modal) {
    const close = () => { modal.hidden = true; };
    $("closeSchemeModal")?.addEventListener("click", close);
    $("modalDone")?.addEventListener("click", close);
    modal.addEventListener("click", event => { if (event.target === modal) close(); });
    document.querySelectorAll(".demo-apply").forEach(button => button.addEventListener("click", () => {
      $("modalTitle").textContent = button.dataset.scheme || "Demo scheme";
      modal.hidden = false;
      $("modalDone").focus();
    }));
  }

  // Progressive enhancement: content remains usable if GSAP/CDN is unavailable.
  const revealItems = document.querySelectorAll(".reveal");
  if ("IntersectionObserver" in window) {
    const observer = new IntersectionObserver(entries => entries.forEach(entry => {
      if (entry.isIntersecting) { entry.target.classList.add("is-visible"); observer.unobserve(entry.target); }
    }), { threshold: 0.12 });
    revealItems.forEach(item => observer.observe(item));
  } else revealItems.forEach(item => item.classList.add("is-visible"));
  if (window.gsap && !window.matchMedia("(prefers-reduced-motion: reduce)").matches) {
    window.gsap.from(".site-header", { y: -18, opacity: 0, duration: .7, ease: "power2.out" });
    if (document.querySelector(".hero-copy")) {
      window.gsap.from(".hero-copy > *", { y: 24, opacity: 0, stagger: .1, duration: .8, ease: "power3.out", delay: .15 });
      window.gsap.from(".glass-card", { y: 35, rotateY: -18, opacity: 0, duration: 1, ease: "power3.out", delay: .35 });
    }
    if (window.ScrollTrigger) {
      window.gsap.registerPlugin(window.ScrollTrigger);
      window.gsap.utils.toArray(".step-card,.feature-row").forEach((element, index) => {
        window.gsap.from(element, { y: 28, opacity: 0, duration: .7, delay: (index % 3) * .08,
          scrollTrigger: { trigger: element, start: "top 88%", once: true } });
      });
    }
  }
})();
