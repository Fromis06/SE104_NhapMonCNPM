import { apiRequest } from "../api/client.js";
import { $ } from "../components/dom.js";
import { bindFormSubmit } from "../components/form.js";

export function initLoginView({ onLoginSuccess }) {
  const form = $("#login-form");
  const submitButton = $("#login-submit");
  const errorBox = $("#login-error");

  bindFormSubmit(form, submitButton, async (formData) => {
    errorBox.hidden = true;
    errorBox.textContent = "";

    const username = String(formData.get("username") || "").trim();
    const password = String(formData.get("password") || "");

    if (!username || !password) {
      errorBox.textContent = "Vui lòng nhập đầy đủ tên đăng nhập và mật khẩu.";
      errorBox.hidden = false;
      return;
    }

    try {
      const user = await apiRequest("/auth/login", {
        method: "POST",
        body: { username, password },
        skipAuthRefresh: true,
      });
      form.reset();
      await onLoginSuccess(user);
    } catch (error) {
      errorBox.textContent = error.message || "Đăng nhập không thành công.";
      errorBox.hidden = false;
    }
  });
}
