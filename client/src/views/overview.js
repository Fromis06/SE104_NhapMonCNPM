import { apiRequest } from "../api/client.js";
import { clearElement, createCard, el } from "../components/dom.js";
import { showToast } from "../components/toast.js";
import {
  getActiveSubjects,
  getSelectedYearId,
  getTeacherClassrooms,
  isManager,
} from "../state/store.js";

const SHORTCUTS = [
  {
    id: "admission",
    title: "Tiếp nhận học sinh (BM1)",
    desc: "Thêm hồ sơ học sinh mới theo quy định độ tuổi hiện hành.",
    managerOnly: true,
  },
  {
    id: "classes",
    title: "Danh sách lớp (BM2)",
    desc: "Xem danh sách học sinh theo lớp, xếp lớp và chuyển lớp.",
    managerOnly: false,
  },
  {
    id: "students",
    title: "Tra cứu học sinh (BM3)",
    desc: "Tìm kiếm học sinh theo mã, họ tên và điểm trung bình học kỳ.",
    managerOnly: false,
  },
  {
    id: "grades",
    title: "Bảng điểm môn học (BM4)",
    desc: "Nhập và cập nhật điểm 15 phút, 1 tiết theo phân công giảng dạy.",
    managerOnly: false,
  },
  {
    id: "reports",
    title: "Báo cáo tổng kết (BM5)",
    desc: "Tổng hợp số lượng và tỷ lệ đạt theo môn học hoặc toàn học kỳ.",
    managerOnly: false,
  },
  {
    id: "rules",
    title: "Quy định & Danh mục (QĐ6)",
    desc: "Điều chỉnh tuổi, sĩ số tối đa, điểm đạt, danh mục lớp và môn học.",
    managerOnly: true,
  },
];

function createStatCard(label, value) {
  return el("article", { className: "stat-card" }, [
    el("p", { className: "stat-label", text: label }),
    el("p", { className: "stat-value", text: value }),
  ]);
}

export async function renderOverviewView(container, { onNavigate }) {
  clearElement(container);
  const yearId = getSelectedYearId();
  if (!yearId) {
    container.appendChild(
      createCard({
        title: "Chưa có năm học",
        body: el("p", { text: "Hệ thống chưa có dữ liệu năm học để hiển thị." }),
      })
    );
    return;
  }

  let rules = null;
  let totalStudents = 0;
  try {
    const [rulesData, studentPage] = await Promise.all([
      apiRequest("/rules"),
      apiRequest("/students", {
        query: { school_year_id: yearId, page: 1, page_size: 1 },
      }),
    ]);
    rules = rulesData;
    totalStudents = studentPage.total;
  } catch (error) {
    showToast(error.message, { isError: true });
    return;
  }

  const classrooms = getTeacherClassrooms(yearId);
  const activeSubjects = getActiveSubjects();

  const statsGrid = el("section", { className: "grid-4", "aria-label": "Chỉ số tổng quan" }, [
    createStatCard("Học sinh trong phạm vi", String(totalStudents)),
    createStatCard("Lớp học trong năm", String(classrooms.length)),
    createStatCard("Môn đang sử dụng", String(activeSubjects.length)),
    createStatCard(
      "Quy định (QĐ1 / QĐ2 / QĐ5)",
      `${rules.min_age}–${rules.max_age} tuổi · ≤${rules.max_size} HS · ≥${rules.pass_score}`
    ),
  ]);

  const visibleShortcuts = SHORTCUTS.filter((item) => !item.managerOnly || isManager());
  const shortcutGrid = el(
    "div",
    { className: "shortcut-grid" },
    visibleShortcuts.map((item) =>
      el(
        "button",
        {
          type: "button",
          className: "shortcut-card",
          onClick: () => onNavigate(item.id),
        },
        [
          el("span", { className: "shortcut-title", text: item.title }),
          el("span", { className: "shortcut-desc", text: item.desc }),
        ]
      )
    )
  );

  container.appendChild(statsGrid);
  container.appendChild(
    createCard({
      title: "Chức năng nghiệp vụ",
      description: "Chọn phân hệ làm việc theo quyền hạn tài khoản hiện tại.",
      body: shortcutGrid,
    })
  );
}
