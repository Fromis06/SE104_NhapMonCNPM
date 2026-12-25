import { apiRequest, refreshSessionToken } from "./api/client.js";
import { $ } from "./components/dom.js";
import { showToast } from "./components/toast.js";
import { isManager, resetSessionState, setUser, store } from "./state/store.js";
import { initLoginView } from "./views/login.js";

function showLoginScreen() {
  $("#login-view").hidden = false;
  $("#workspace-view").hidden = true;
}

function showWorkspaceScreen() {
  $("#login-view").hidden = true;
  $("#workspace-view").hidden = false;
}

function renderUserBadge() {
  $("#user-name").textContent = store.user ? store.user.name : "";
  $("#user-role").textContent = isManager() ? "Ban quản lý" : "Giáo viên bộ môn";
}

function enterWorkspace(user) {
  setUser(user);
  renderUserBadge();
  showWorkspaceScreen();
}

async function handleLogout() {
  const logoutBtn = $("#logout-button");
  logoutBtn.disabled = true;
  try {
    await apiRequest("/auth/logout", { method: "POST" });
  } catch {
    // Đảm bảo vẫn thoát giao diện ngay cả khi phiên đã hết hạn phía server.
  } finally {
    logoutBtn.disabled = false;
    resetSessionState();
    showLoginScreen();
    showToast("Đã đăng xuất khỏi hệ thống.");
  }
}

async function restoreSession() {
  try {
    const user = await apiRequest("/auth/me", { skipAuthRefresh: true });
    enterWorkspace(user);
    return;
  } catch {
    // Thử làm mới phiên bằng Refresh Token HttpOnly nếu Access Token đã hết hạn.
  }

  try {
    const refreshedUser = await refreshSessionToken();
    enterWorkspace(refreshedUser);
  } catch {
    resetSessionState();
    showLoginScreen();
  }
}

function bootstrap() {
  store.onSessionExpired = () => {
    showLoginScreen();
    showToast("Phiên đăng nhập đã hết hạn, vui lòng đăng nhập lại.", { isError: true });
  };

  initLoginView({
    onLoginSuccess: (user) => {
      enterWorkspace(user);
      showToast(`Xin chào, ${user.name}!`);
    },
  });

  $("#logout-button").addEventListener("click", handleLogout);
  restoreSession();
}

bootstrap();
