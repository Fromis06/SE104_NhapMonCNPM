import { apiRequest, refreshSessionToken } from "./api/client.js";
import { $, clearElement, el } from "./components/dom.js";
import { showToast } from "./components/toast.js";
import { isManager, resetSessionState, setCatalog, setUser, store } from "./state/store.js";
import { renderAdmissionView } from "./views/admission.js";
import { renderClassesView } from "./views/classes.js";
import { renderGradesView } from "./views/grades.js";
import { initLoginView } from "./views/login.js";
import { renderOverviewView } from "./views/overview.js";
import { renderReportsView } from "./views/reports.js";
import { renderRulesView } from "./views/rules.js";
import { renderStudentsView } from "./views/students.js";

const NAV_ITEMS = [
  {
    id: "overview",
    label: "Tổng quan",
    subtitle: "Tình hình chung và lối tắt nghiệp vụ",
    managerOnly: false,
  },
  {
    id: "admission",
    label: "Tiếp nhận học sinh",
    subtitle: "Lập hồ sơ học sinh mới theo BM1 và QĐ1",
    managerOnly: true,
  },
  {
    id: "classes",
    label: "Danh sách lớp",
    subtitle: "Quản lý danh sách lớp BM2, xếp lớp và chuyển lớp",
    managerOnly: false,
  },
  {
    id: "students",
    label: "Tra cứu học sinh",
    subtitle: "Tra cứu hồ sơ và điểm trung bình học kỳ BM3",
    managerOnly: false,
  },
  {
    id: "grades",
    label: "Bảng điểm môn học",
    subtitle: "Nhập điểm 15 phút và 1 tiết theo BM4",
    managerOnly: false,
  },
  {
    id: "reports",
    label: "Báo cáo tổng kết",
    subtitle: "Tổng hợp báo cáo môn BM5.1 và học kỳ BM5.2",
    managerOnly: false,
  },
  {
    id: "rules",
    label: "Quy định & Danh mục",
    subtitle: "Điều chỉnh quy định QĐ6, lớp học và môn học",
    managerOnly: true,
  },
];

function showLoginScreen() {
  $("#login-view").hidden = false;
  $("#workspace-view").hidden = true;
}

function showWorkspaceScreen() {
  $("#login-view").hidden = true;
  $("#workspace-view").hidden = false;
}

function renderSidebarNav() {
  const nav = $("#sidebar-nav");
  clearElement(nav);
  const visibleItems = NAV_ITEMS.filter((item) => !item.managerOnly || isManager());
  for (const item of visibleItems) {
    nav.appendChild(
      el("button", {
        type: "button",
        className: item.id === store.activeView ? "nav-item is-active" : "nav-item",
        text: item.label,
        onClick: () => navigateTo(item.id),
      })
    );
  }
}

function renderYearSelector() {
  const select = $("#global-year-select");
  clearElement(select);
  for (const year of store.catalog.school_years) {
    select.appendChild(
      el("option", {
        value: String(year.id),
        text: year.name,
        selected: year.id === store.selectedYearId,
      })
    );
  }
}

function renderUserBadge() {
  $("#user-name").textContent = store.user ? store.user.name : "";
  $("#user-role").textContent = isManager() ? "Ban quản lý" : "Giáo viên bộ môn";
}

async function reloadCatalogAndCurrentView() {
  const catalog = await apiRequest("/catalog");
  setCatalog(catalog);
  renderYearSelector();
  await renderActiveView();
}

async function renderActiveView() {
  const viewRoot = $("#view-root");
  const navMeta = NAV_ITEMS.find((item) => item.id === store.activeView) || NAV_ITEMS[0];

  if (navMeta.managerOnly && !isManager()) {
    store.activeView = "overview";
    return renderActiveView();
  }

  $("#page-title").textContent = navMeta.label;
  $("#page-subtitle").textContent = navMeta.subtitle;
  renderSidebarNav();

  switch (store.activeView) {
    case "overview":
      await renderOverviewView(viewRoot, { onNavigate: navigateTo });
      break;
    case "admission":
      await renderAdmissionView(viewRoot);
      break;
    case "classes":
      await renderClassesView(viewRoot);
      break;
    case "students":
      await renderStudentsView(viewRoot);
      break;
    case "grades":
      await renderGradesView(viewRoot);
      break;
    case "reports":
      await renderReportsView(viewRoot);
      break;
    case "rules":
      await renderRulesView(viewRoot, { onCatalogChanged: reloadCatalogAndCurrentView });
      break;
    default:
      await renderOverviewView(viewRoot, { onNavigate: navigateTo });
  }
}

async function navigateTo(viewId) {
  store.activeView = viewId;
  await renderActiveView();
}

async function enterWorkspace(user) {
  setUser(user);
  const catalog = await apiRequest("/catalog");
  setCatalog(catalog);
  store.activeView = "overview";
  renderUserBadge();
  renderYearSelector();
  showWorkspaceScreen();
  await renderActiveView();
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
    await enterWorkspace(user);
    return;
  } catch {
    // Thử làm mới phiên bằng Refresh Token HttpOnly nếu Access Token đã hết hạn.
  }

  try {
    const refreshedUser = await refreshSessionToken();
    await enterWorkspace(refreshedUser);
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
    onLoginSuccess: async (user) => {
      await enterWorkspace(user);
      showToast(`Xin chào, ${user.name}!`);
    },
  });

  $("#logout-button").addEventListener("click", handleLogout);
  $("#global-year-select").addEventListener("change", async (event) => {
    store.selectedYearId = Number(event.target.value);
    await renderActiveView();
  });

  restoreSession();
}

bootstrap();
