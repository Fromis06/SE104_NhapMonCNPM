import { $ } from "./dom.js";

let hideTimerId = null;

export function showToast(message, { isError = false, durationMs = 3600 } = {}) {
  const toastNode = $("#toast");
  if (!toastNode) {
    return;
  }
  toastNode.textContent = message;
  toastNode.classList.toggle("is-error", isError);
  toastNode.hidden = false;

  if (hideTimerId !== null) {
    window.clearTimeout(hideTimerId);
  }
  hideTimerId = window.setTimeout(() => {
    toastNode.hidden = true;
    hideTimerId = null;
  }, durationMs);
}
