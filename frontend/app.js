(() => {
  "use strict";

  const COLLEGE_NAME = "Dr. Manmohan Singh Earth Sciences University (ESUT)";

  const INITIAL_GREETING =
    `👋 **Hello! Welcome to the ${COLLEGE_NAME} Student Assistant.**\n\n` +
    `I am here to answer all your academic and campus questions. You can ask me about:\n` +
    `• 📚 **Syllabus & Subjects** per semester for CSE, ECE, EEE, IT, Mining & B.Sc\n` +
    `• 📋 **Exam notifications & fee structure** (Regular & Backlog)\n` +
    `• 🗓️ **Academic Calendar 2025–2026** (Dates, Mids, Semesters, Holidays)\n` +
    `• 📜 **Academic Regulations** (Attendance rules, Condonation, Pass Marks, Grading)\n` +
    `• 🎓 **Placements & Industrial Visits** (Recruiters, Placement Cell, Training)\n` +
    `• 👨‍🏫 **Faculty Directory** across all departments\n` +
    `• 🏆 **Campus Facilities** (Boys & Girls Hostels, Sports, Library, CMS Portal)\n\n` +
    `*How can I assist you today?*`;

  // DOM Elements
  const sidebar = document.getElementById("sidebar");
  const sidebarBackdrop = document.getElementById("sidebarBackdrop");
  const openSidebarBtn = document.getElementById("openSidebarBtn");
  const closeSidebarBtn = document.getElementById("closeSidebarBtn");
  const newChatBtn = document.getElementById("newChatBtn");
  const mobileNewChatBtn = document.getElementById("mobileNewChatBtn");
  const topicFilter = document.getElementById("topicFilter");
  const chatScrollContainer = document.getElementById("chatScrollContainer");
  const messagesList = document.getElementById("messagesList");
  const bottomAnchor = document.getElementById("bottomAnchor");
  const chatForm = document.getElementById("chatForm");
  const questionInput = document.getElementById("questionInput");
  const sendBtn = document.getElementById("sendBtn");

  // Session state
  let sessionId = generateSessionId();
  let isSubmitting = false;

  function generateSessionId() {
    if (window.crypto && typeof window.crypto.randomUUID === "function") {
      return window.crypto.randomUUID();
    }
    return "sess-" + Date.now() + "-" + Math.random().toString(36).slice(2, 9);
  }

  // ── Sidebar Mobile Drawer Controls ──
  function openSidebar() {
    sidebar.classList.add("open");
    sidebarBackdrop.classList.add("visible");
    document.body.style.overflow = "hidden";
  }

  function closeSidebar() {
    sidebar.classList.remove("open");
    sidebarBackdrop.classList.remove("visible");
    document.body.style.overflow = "";
  }

  openSidebarBtn?.addEventListener("click", openSidebar);
  closeSidebarBtn?.addEventListener("click", closeSidebar);
  sidebarBackdrop?.addEventListener("click", closeSidebar);

  // Close drawer when selecting topic or link on mobile
  topicFilter?.addEventListener("change", () => {
    if (window.innerWidth <= 768) {
      closeSidebar();
    }
  });

  // ── Safe HTML Escaping & Lightweight Markdown Renderer ──
  function escapeHtml(str) {
    return str
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;")
      .replace(/'/g, "&#39;");
  }

  function formatInline(text) {
    let safe = escapeHtml(text);
    // Inline code
    safe = safe.replace(/`([^`]+)`/g, "<code>$1</code>");
    // Markdown links [label](url)
    safe = safe.replace(
      /\[([^\]]+)\]\((https?:\/\/[^\s)]+)\)/g,
      '<a href="$2" target="_blank" rel="noopener noreferrer">$1</a>'
    );
    // Bare URLs preceded by start-of-string or whitespace
    safe = safe.replace(
      /(^|\s)(https?:\/\/[^\s<)]+)/g,
      '$1<a href="$2" target="_blank" rel="noopener noreferrer">$2</a>'
    );
    // Bold **text**
    safe = safe.replace(/\*\*([^*]+)\*\*/g, "<strong>$1</strong>");
    // Italic *text*
    safe = safe.replace(/(^|[^*])\*([^*]+)\*(?!\*)/g, "$1<em>$2</em>");
    return safe;
  }

  function renderMarkdown(markdown) {
    if (!markdown) return "";
    const lines = markdown.replace(/\r\n/g, "\n").split("\n");
    const htmlParts = [];
    let listType = null; // "ul" or "ol"

    const closeList = () => {
      if (listType) {
        htmlParts.push(`</${listType}>`);
        listType = null;
      }
    };

    for (const rawLine of lines) {
      const line = rawLine.trim();

      if (!line) {
        closeList();
        continue;
      }

      // Headings
      if (line.startsWith("### ")) {
        closeList();
        htmlParts.push(`<h4>${formatInline(line.slice(4))}</h4>`);
        continue;
      }
      if (line.startsWith("## ")) {
        closeList();
        htmlParts.push(`<h3>${formatInline(line.slice(3))}</h3>`);
        continue;
      }

      // Unordered list items: • or - or *
      const ulMatch = line.match(/^(?:•|-|\*)\s+(.*)$/);
      if (ulMatch) {
        if (listType !== "ul") {
          closeList();
          listType = "ul";
          htmlParts.push("<ul>");
        }
        htmlParts.push(`<li>${formatInline(ulMatch[1])}</li>`);
        continue;
      }

      // Ordered list items: 1. 2. etc.
      const olMatch = line.match(/^\d+\.\s+(.*)$/);
      if (olMatch) {
        if (listType !== "ol") {
          closeList();
          listType = "ol";
          htmlParts.push("<ol>");
        }
        htmlParts.push(`<li>${formatInline(olMatch[1])}</li>`);
        continue;
      }

      closeList();
      htmlParts.push(`<p>${formatInline(line)}</p>`);
    }

    closeList();
    return htmlParts.join("");
  }

  // ── Auto-Scroll Straight to Bottom ──
  function scrollToBottom(instant = false) {
    requestAnimationFrame(() => {
      bottomAnchor.scrollIntoView({
        behavior: instant ? "auto" : "smooth",
        block: "end",
      });
      if (chatScrollContainer) {
        chatScrollContainer.scrollTop = chatScrollContainer.scrollHeight;
      }
    });
  }

  // ── Append Messages to Chat Thread ──
  function createMessageRow({
    role,
    content,
    question = "",
    latencyMs = null,
    sources = [],
    gatedByThreshold = false,
    isGreeting = false,
  }) {
    const row = document.createElement("div");
    row.className = `message-row ${role}`;

    const avatar = document.createElement("div");
    avatar.className = "avatar";
    avatar.setAttribute("aria-hidden", "true");
    avatar.textContent = role === "assistant" ? "🎓" : "👤";

    const bubbleWrap = document.createElement("div");
    bubbleWrap.className = "bubble-wrap";

    const bubble = document.createElement("div");
    bubble.className = "bubble";

    if (role === "assistant") {
      bubble.innerHTML = renderMarkdown(content);
    } else {
      bubble.textContent = content;
    }

    bubbleWrap.appendChild(bubble);

    // Clickable quick-topic starters on the initial greeting
    if (role === "assistant" && isGreeting) {
      const quickTopics = [
        { label: "📚 Syllabus & Subjects per Semester", query: "Syllabus & Subjects per Semester" },
        { label: "📋 Exam Schedules, Results & Fees", query: "Exam Schedules, Results & Fees" },
        { label: "🗓️ Academic Calendar & Holidays", query: "Academic Calendar & Holidays" },
        { label: "📜 Regulations & Attendance Rules", query: "Regulations & Attendance Rules" },
        { label: "🎓 Placements & Industrial Visits", query: "Placements & Industrial Visits" },
        { label: "👨‍🏫 Faculty Information", query: "Faculty Information" },
        { label: "🏆 Sports & Hostel Facilities", query: "Sports & Hostel Facilities" },
      ];
      const topicsRow = document.createElement("div");
      topicsRow.className = "quick-topics-row";
      topicsRow.setAttribute("aria-label", "Quick topic starters");
      for (const item of quickTopics) {
        const btn = document.createElement("button");
        btn.type = "button";
        btn.className = "quick-topic-btn";
        btn.textContent = item.label;
        btn.addEventListener("click", () => {
          if (isSubmitting) return;
          questionInput.value = item.query;
          resizeInput();
          chatForm.requestSubmit();
        });
        topicsRow.appendChild(btn);
      }
      bubbleWrap.appendChild(topicsRow);
    }

    // Source Citations (Document Filenames & Page References)
    if (role === "assistant" && !isGreeting && !gatedByThreshold && Array.isArray(sources) && sources.length > 0) {
      const seen = new Set();
      const uniqueSources = [];
      for (const s of sources) {
        const name = s.source || "Official Document";
        const page = s.page ?? 1;
        const key = `${name}#${page}`;
        if (!seen.has(key)) {
          seen.add(key);
          uniqueSources.push({ name, page });
        }
        if (uniqueSources.length >= 4) break;
      }

      if (uniqueSources.length > 0) {
        const sourcesRow = document.createElement("div");
        sourcesRow.className = "sources-row";
        sourcesRow.setAttribute("aria-label", "Source documents");

        const label = document.createElement("span");
        label.className = "sources-label";
        label.textContent = "Sources:";
        sourcesRow.appendChild(label);

        for (const item of uniqueSources) {
          const pill = document.createElement("span");
          pill.className = "source-pill";
          pill.textContent = `📄 ${item.name} (p. ${item.page})`;
          sourcesRow.appendChild(pill);
        }
        bubbleWrap.appendChild(sourcesRow);
      }
    }

    // Feedback & Copy Controls on Assistant Answers (skip initial greeting)
    if (role === "assistant" && !isGreeting) {
      const actions = document.createElement("div");
      actions.className = "message-actions";

      if (typeof latencyMs === "number") {
        const meta = document.createElement("span");
        meta.className = "latency-tag";
        meta.textContent = `⏱️ ${Math.round(latencyMs)} ms`;
        actions.appendChild(meta);
      }

      const copyBtn = document.createElement("button");
      copyBtn.type = "button";
      copyBtn.className = "action-btn";
      copyBtn.textContent = "📋 Copy";
      copyBtn.addEventListener("click", async () => {
        try {
          await navigator.clipboard.writeText(content);
          copyBtn.textContent = "✓ Copied";
          setTimeout(() => {
            copyBtn.textContent = "📋 Copy";
          }, 1500);
        } catch {
          copyBtn.textContent = "Copy unavailable";
        }
      });

      const upBtn = document.createElement("button");
      upBtn.type = "button";
      upBtn.className = "action-btn";
      upBtn.title = "Helpful answer";
      upBtn.textContent = "👍";

      const downBtn = document.createElement("button");
      downBtn.type = "button";
      downBtn.className = "action-btn";
      downBtn.title = "Not helpful";
      downBtn.textContent = "👎";

      const handleVote = async (rating, selectedBtn) => {
        upBtn.disabled = true;
        downBtn.disabled = true;
        selectedBtn.classList.add("selected");
        try {
          await fetch("/feedback", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({
              question,
              answer: content.slice(0, 300),
              rating,
            }),
          });
        } catch {
          // Non-blocking feedback logging
        }
      };

      upBtn.addEventListener("click", () => handleVote("helpful", upBtn));
      downBtn.addEventListener("click", () => handleVote("not_helpful", downBtn));

      actions.appendChild(copyBtn);
      actions.appendChild(upBtn);
      actions.appendChild(downBtn);
      bubbleWrap.appendChild(actions);
    }

    row.appendChild(avatar);
    row.appendChild(bubbleWrap);
    messagesList.appendChild(row);
    scrollToBottom();
    return row;
  }

  function createTypingRow() {
    const row = document.createElement("div");
    row.className = "message-row assistant";
    row.id = "typingRow";

    const avatar = document.createElement("div");
    avatar.className = "avatar";
    avatar.setAttribute("aria-hidden", "true");
    avatar.textContent = "🎓";

    const bubbleWrap = document.createElement("div");
    bubbleWrap.className = "bubble-wrap";

    const bubble = document.createElement("div");
    bubble.className = "bubble";
    bubble.innerHTML = `
      <div class="typing-indicator">
        <div class="typing-dots"><span></span><span></span><span></span></div>
        <span>Searching official university records...</span>
      </div>
    `;

    bubbleWrap.appendChild(bubble);
    row.appendChild(avatar);
    row.appendChild(bubbleWrap);
    messagesList.appendChild(row);
    scrollToBottom();
    return row;
  }

  // ── Reset / Initialize Chat ──
  async function resetChat() {
    const oldSessionId = sessionId;
    sessionId = generateSessionId();
    messagesList.innerHTML = "";
    createMessageRow({
      role: "assistant",
      content: INITIAL_GREETING,
      isGreeting: true,
    });
    closeSidebar();
    questionInput.focus();
    scrollToBottom(true);

    try {
      await fetch(`/session/${encodeURIComponent(oldSessionId)}`, { method: "DELETE" });
    } catch {
      // Ignore cleanup errors
    }
  }

  newChatBtn?.addEventListener("click", resetChat);
  mobileNewChatBtn?.addEventListener("click", resetChat);

  // ── Auto-resize Textarea & Enter-to-Send ──
  function resizeInput() {
    questionInput.style.height = "auto";
    questionInput.style.height = Math.min(questionInput.scrollHeight, 140) + "px";
    sendBtn.disabled = isSubmitting || questionInput.value.trim().length === 0;
  }

  questionInput.addEventListener("input", resizeInput);

  questionInput.addEventListener("keydown", (e) => {
    if (e.key === "Enter" && !e.shiftKey) {
      e.preventDefault();
      if (!sendBtn.disabled) {
        chatForm.requestSubmit();
      }
    }
  });

  // ── Submit Question to /ask API ──
  chatForm.addEventListener("submit", async (e) => {
    e.preventDefault();
    const question = questionInput.value.trim();
    if (!question || isSubmitting) return;

    isSubmitting = true;
    questionInput.value = "";
    resizeInput();

    // 1. Show user message & jump to bottom
    createMessageRow({ role: "user", content: question });
    const typingRow = createTypingRow();

    const category = topicFilter.value || null;
    const t0 = performance.now();

    try {
      const response = await fetch("/ask", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          question,
          session_id: sessionId,
          category,
        }),
      });

      typingRow.remove();

      if (!response.ok) {
        let errorMessage = `Server returned HTTP ${response.status}`;
        try {
          const errBody = await response.json();
          if (errBody && errBody.detail) {
            errorMessage = typeof errBody.detail === "string" ? errBody.detail : JSON.stringify(errBody.detail);
          }
        } catch {
          // Keep default HTTP status message
        }
        throw new Error(errorMessage);
      }

      const data = await response.json();
      const latency = typeof data.latency_ms === "number" ? data.latency_ms : performance.now() - t0;

      createMessageRow({
        role: "assistant",
        content: data.answer || "I couldn't find this in the available documents.",
        question,
        latencyMs: latency,
        sources: Array.isArray(data.sources) ? data.sources : [],
        gatedByThreshold: Boolean(data.gated_by_threshold),
      });
    } catch (err) {
      typingRow.remove();
      createMessageRow({
        role: "assistant",
        content: `I apologize, I encountered a connection error while retrieving the answer (${err.message}). Please ensure the backend server is running and try again.`,
        question,
      });
    } finally {
      isSubmitting = false;
      resizeInput();
      questionInput.focus();
      scrollToBottom();
    }
  });

  // ── Boot with Mandatory First Greeting ──
  createMessageRow({
    role: "assistant",
    content: INITIAL_GREETING,
    isGreeting: true,
  });
  resizeInput();
})();
