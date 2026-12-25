import { apiRequest } from "../api/client.js";
import { clearElement, createButton, createCard, el, formatScore } from "../components/dom.js";
import { createField, createSelect } from "../components/form.js";
import { createDataTable } from "../components/table.js";
import { showToast } from "../components/toast.js";
import {
  getSelectedYearId,
  getSubjectsForClassroom,
  getTeacherClassrooms,
} from "../state/store.js";

function parseNullableScore(rawValue) {
  const trimmed = String(rawValue ?? "").trim();
  if (trimmed === "") {
    return null;
  }
  return trimmed;
}

export async function renderGradesView(container) {
  clearElement(container);
  const yearId = getSelectedYearId();
  const classrooms = getTeacherClassrooms(yearId);

  if (!yearId || classrooms.length === 0) {
    container.appendChild(
      createCard({
        title: "Bảng điểm môn học (BM4)",
        body: el("p", { text: "Chưa có lớp học nào thuộc phạm vi giảng dạy của tài khoản này." }),
      })
    );
    return;
  }

  let selectedClassroomId = classrooms[0].id;
  let subjects = getSubjectsForClassroom(selectedClassroomId);
  let selectedSubjectId = subjects.length > 0 ? subjects[0].id : null;
  let selectedSemester = 1;

  const tableHost = el("div");
  const subjectSelect = createSelect({
    id: "grade-subject-select",
    name: "subject_id",
    options: [],
    onChange: async (event) => {
      selectedSubjectId = Number(event.target.value) || null;
      await loadGradebook();
    },
  });

  function syncSubjectOptions() {
    subjects = getSubjectsForClassroom(selectedClassroomId);
    clearElement(subjectSelect);
    if (subjects.length === 0) {
      selectedSubjectId = null;
      subjectSelect.appendChild(el("option", { value: "", text: "Không có môn khả dụng" }));
      return;
    }
    const stillValid = subjects.some((item) => item.id === selectedSubjectId);
    if (!stillValid) {
      selectedSubjectId = subjects[0].id;
    }
    for (const subject of subjects) {
      subjectSelect.appendChild(
        el("option", {
          value: String(subject.id),
          text: subject.name,
          selected: subject.id === selectedSubjectId,
        })
      );
    }
  }

  async function loadGradebook() {
    clearElement(tableHost);
    if (!selectedClassroomId || !selectedSubjectId) {
      tableHost.appendChild(
        el("p", {
          className: "empty-state",
          text: "Chưa có môn học đang hoạt động được phân công cho lớp này.",
        })
      );
      return;
    }

    tableHost.appendChild(el("p", { className: "empty-state", text: "Đang tải bảng điểm..." }));

    try {
      const rows = await apiRequest("/grades", {
        query: {
          classroom_id: selectedClassroomId,
          subject_id: selectedSubjectId,
          semester: selectedSemester,
        },
      });

      clearElement(tableHost);
      tableHost.appendChild(
        createDataTable({
          columns: [
            { label: "STT", numeric: true, render: (_row, idx) => String(idx + 1) },
            { label: "Mã HS", key: "code" },
            { label: "Họ và tên", key: "name" },
            {
              label: "Điểm 15 phút",
              numeric: true,
              render: (row) => {
                const input = el("input", {
                  type: "number",
                  step: "0.01",
                  min: "0",
                  max: "10",
                  className: "score-input",
                  value: row.short_score ?? "",
                  placeholder: "Trống",
                  "aria-label": `Điểm 15 phút của ${row.name}`,
                });
                row._shortInput = input;
                return input;
              },
            },
            {
              label: "Điểm 1 tiết",
              numeric: true,
              render: (row) => {
                const input = el("input", {
                  type: "number",
                  step: "0.01",
                  min: "0",
                  max: "10",
                  className: "score-input",
                  value: row.long_score ?? "",
                  placeholder: "Trống",
                  "aria-label": `Điểm 1 tiết của ${row.name}`,
                });
                row._longInput = input;
                return input;
              },
            },
            {
              label: "TB môn",
              numeric: true,
              render: (row) => {
                const badge = el("span", { text: formatScore(row.average) });
                row._avgNode = badge;
                return badge;
              },
            },
            {
              label: "Thao tác",
              render: (row) => {
                const saveButton = createButton("Lưu", {
                  variant: "primary",
                  size: "sm",
                  onClick: async () => {
                    saveButton.disabled = true;
                    try {
                      const updated = await apiRequest("/grades", {
                        method: "PUT",
                        body: {
                          enrollment_id: row.enrollment_id,
                          subject_id: selectedSubjectId,
                          semester: selectedSemester,
                          short_score: parseNullableScore(row._shortInput.value),
                          long_score: parseNullableScore(row._longInput.value),
                        },
                      });
                      row._avgNode.textContent = formatScore(updated.average);
                      showToast(`Đã lưu điểm cho ${row.name}.`);
                    } catch (error) {
                      showToast(error.message, { isError: true });
                    } finally {
                      saveButton.disabled = false;
                    }
                  },
                });
                return saveButton;
              },
            },
          ],
          rows,
          emptyText: "Lớp học chưa có học sinh để nhập điểm.",
        })
      );
    } catch (error) {
      clearElement(tableHost);
      showToast(error.message, { isError: true });
    }
  }

  const classSelect = createSelect({
    id: "grade-class-select",
    name: "classroom_id",
    options: classrooms.map((item) => ({ value: item.id, label: item.name })),
    selectedValue: selectedClassroomId,
    onChange: async (event) => {
      selectedClassroomId = Number(event.target.value);
      syncSubjectOptions();
      await loadGradebook();
    },
  });

  const semesterSelect = createSelect({
    id: "grade-semester-select",
    name: "semester",
    options: [
      { value: 1, label: "Học kỳ 1" },
      { value: 2, label: "Học kỳ 2" },
    ],
    selectedValue: selectedSemester,
    onChange: async (event) => {
      selectedSemester = Number(event.target.value);
      await loadGradebook();
    },
  });

  const printButton = createButton("In bảng điểm BM4", {
    onClick: () => window.print(),
  });

  syncSubjectOptions();

  const toolbar = el("div", { className: "toolbar" }, [
    createField({ id: "grade-class-select", label: "Lớp", input: classSelect }),
    createField({ id: "grade-subject-select", label: "Môn học", input: subjectSelect }),
    createField({ id: "grade-semester-select", label: "Học kỳ", input: semesterSelect }),
    el("div", { className: "toolbar-spacer" }, [printButton]),
  ]);

  container.appendChild(
    createCard({
      title: "Nhận bảng điểm môn học (BM4)",
      description:
        "Để trống ô điểm biểu diễn chưa nhập (NULL), không tự quy đổi về 0. Điểm trung bình làm tròn 1 chữ số thập phân.",
      body: [toolbar, tableHost],
    })
  );

  await loadGradebook();
}
