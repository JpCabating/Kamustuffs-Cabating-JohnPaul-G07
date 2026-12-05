const thread = document.querySelector("#message-thread");
const readForm = document.querySelector("#message-read");
const composer = document.querySelector("#message-composer");
const badge = document.querySelector("#message-nav-count");
const announcement = document.querySelector("#message-update");
const refreshInterval = 15000;

async function refreshConversation() {
  if (!document.hidden) {
    try {
      const state = thread.firstElementChild;
      const url = new URL(thread.dataset.refresh, window.location.href);
      url.search = new URLSearchParams({ last: state.dataset.last, status: state.dataset.status });
      const response = await fetch(url);
      if (response.redirected || [403, 404].includes(response.status)) {
        composer.hidden = true;
        readForm.hidden = true;
        return;
      }
      if (response.ok && response.status !== 204) {
        const history = thread.querySelector(".message-history");
        const nearBottom = !history || history.scrollHeight - history.scrollTop - history.clientHeight < 60;
        const scrollTop = history?.scrollTop ?? 0;
        const parsed = new DOMParser().parseFromString(await response.text(), "text/html");
        const replacement = parsed.querySelector(".message-thread-state");
        if (replacement) {
          thread.replaceChildren(replacement);
          const updatedHistory = thread.querySelector(".message-history");
          if (updatedHistory) updatedHistory.scrollTop = nearBottom ? updatedHistory.scrollHeight : scrollTop;
          composer.hidden = replacement.dataset.open !== "yes";
          announcement.textContent = replacement.dataset.open === "no" ? "Conversation closed."
            : replacement.dataset.last !== state.dataset.last ? "New messages arrived." : "";
        }
      }
      const current = thread.firstElementChild;
      if (!document.hidden && current.dataset.unread === "yes") {
        readForm.elements.through.value = current.dataset.last;
        readForm.hidden = false;
        const result = await fetch(readForm.action, {
          method: "POST",
          headers: { Accept: "application/json" },
          body: new FormData(readForm),
        });
        if (result.ok && !result.redirected) {
          const { unread } = await result.json();
          current.dataset.unread = "no";
          readForm.hidden = true;
          document.querySelector('.message-row[aria-current="page"] .message-count')?.remove();
          badge.textContent = unread;
          badge.setAttribute("aria-label", `${unread} unread messages`);
          badge.hidden = unread === 0;
        }
      }
    } catch {
      // Leave the visible history and draft in place when the connection drops.
    }
  }
  window.setTimeout(refreshConversation, refreshInterval);
}

const initialHistory = thread.querySelector(".message-history");
if (initialHistory) initialHistory.scrollTop = initialHistory.scrollHeight;
refreshConversation();
