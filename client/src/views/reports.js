import { apiRequest } from "../api/client.js";
import { clearElement, createButton, createCard, el, formatRate } from "../components/dom.js";
import { createField, createSelect } from "../components/form.js";
import { createDataTable } from "../components/table.js";
import { showToast } from "../components/toast.js";
import { getReportSubjects, getSelectedYearId } from "../state/store.js";

export async function renderReportsView(container) {
  clearElement(container);
  const yearId = getSelectedYearId();
  if (!yearId) {
    container.appendChild(
      createCard({
        title: "Báo cáo tổng kết (BM5)",
        body: el("p", { text: "Chưa có năm học để lập báo cáo." }),
      })
    );
    return;
  }

  const subjects = getReportSubjects();
  let selectedSemester = 1;
  let selectedSubjectId = "";

  const metaBanner = el("div", { className: "meta-banner" });
  const tableHost = el("div");

  async function loadReport() {
    clearElement(tableHost);
    tableHost.appendChild(el("p", { className: "empty-state", text: "Đang tổng hợp báo cáo..." }));

    try {
      const data = await apiRequest("/reports", {
        query: {
          school_year_id: yearId,
          semester: selectedSemester,
          subject_id: selectedSubjectId || undefined,
        },
      });

      const reportTypeLabel = selectedSubjectId
        ? "Báo cáo tổng kết môn (BM5.1)"
        : "Báo cáo tổng kết học kỳ (BM5.2)";
      metaBanner.textContent = `${reportTypeLabel} · Học kỳ ${selectedSemester} · Quy định v${data.rule_version} (Điểm đạt ≥ ${data.pass_score})`;

      clearElement(tableHost);
      tableHost.appendChild(
        createDataTable({
          columns: [
            { label: "STT", numeric: true, render: (_row, idx) => String(idx + 1) },
            { label: "Lớp", key: "classroom_name" },
            { label: "Sĩ số", numeric: true, key: "size" },
            { label: "Đủ điểm", numeric: true, key: "complete" },
            { label: "Thiếu điểm", numeric: true, key: "missing" },
            { label: "Số lượng đạt", numeric: true, key: "passed" },
            {
              label: "Tỷ lệ đạt",
              numeric: true,
              render: (row) => formatRate(row.rate),
            },
          ],
          rows: data.items,
          emptyText: "Không có lớp học nào trong phạm vi báo cáo.",
        })
      );
    } catch (error) {
      clearElement(tableHost);
      showToast(error.message, { isError: true });
    }
  }

  const semesterSelect = createSelect({
    id: "report-semester-select",
    name: "semester",
    options: [
      { value: 1, label: "Học kỳ 1" },
      { value: 2, label: "Học kỳ 2" },
    ],
    selectedValue: selectedSemester,
    onChange: async (event) => {
      selectedSemester = Number(event.target.value);
      await loadReport();
    },
  });

  const subjectSelect = createSelect({
    id: "report-subject-select",
    name: "subject_id",
    options: [
      { value: "", label: "Tổng kết học kỳ (BM5.2)" },
      ...subjects.map((item) => ({
        value: item.id,
        label: item.is_active ? `Môn: ${item.name}` : `Môn: ${item.name} (Ngừng dùng)`,
      })),
    ],
    selectedValue: selectedSubjectId,
    onChange: async (event) => {
      selectedSubjectId = event.target.value;
      await loadReport();
    },
  });

  const printButton = createButton("In báo cáo BM5", {
    onClick: () => window.print(),
  });

  const toolbar = el("div", { className: "toolbar" }, [
    createField({ id: "report-semester-select", label: "Học kỳ", input: semesterSelect }),
    createField({ id: "report-subject-select", label: "Loại báo cáo", input: subjectSelect }),
    el("div", { className: "toolbar-spacer" }, [printButton]),
  ]);

  container.appendChild(
    createCard({
      title: "Báo cáo tổng kết môn và học kỳ (BM5.1 / BM5.2)",
      description:
        "Tỷ lệ đạt chỉ tính khi 100% học sinh trong lớp đã có đủ điểm; trường hợp thiếu điểm hiển thị rõ số lượng thiếu.",
      body: [toolbar, metaBanner, tableHost],
    })
  );

  await loadReport();
}
