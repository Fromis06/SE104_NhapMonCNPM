import { apiRequest } from "../api/client.js";
import { clearElement, createButton, createCard, el } from "../components/dom.js";
import { bindFormSubmit, createField, createSelect } from "../components/form.js";
import { createDataTable } from "../components/table.js";
import { showToast } from "../components/toast.js";
import { getSelectedYearId, getTeacherClassrooms, isManager } from "../state/store.js";

async function fetchAllYearStudents(yearId) {
  const items = [];
  let page = 1;
  while (true) {
    const response = await apiRequest("/students", {
      query: { school_year_id: yearId, page, page_size: 100 },
    });
    items.push(...response.items);
    if (items.length >= response.total || response.items.length === 0) {
      break;
    }
    page += 1;
  }
  return items;
}

export async function renderClassesView(container) {
  clearElement(container);
  const yearId = getSelectedYearId();
  const classrooms = getTeacherClassrooms(yearId);

  if (!yearId || classrooms.length === 0) {
    container.appendChild(
      createCard({
        title: "Danh sách lớp (BM2)",
        body: el("p", { text: "Chưa có lớp học nào trong phạm vi hiển thị của năm học này." }),
      })
    );
    return;
  }

  let maxSize = 40;
  try {
    const rules = await apiRequest("/rules");
    maxSize = rules.max_size;
  } catch (error) {
    showToast(error.message, { isError: true });
  }

  let selectedClassroomId = classrooms[0].id;
  const rosterHost = el("div");
  const sizeBanner = el("div", { className: "meta-banner" });

  async function loadRoster() {
    clearElement(rosterHost);
    rosterHost.appendChild(
      el("p", { className: "empty-state", text: "Đang tải danh sách lớp..." })
    );
    try {
      const response = await apiRequest("/students", {
        query: {
          school_year_id: yearId,
          classroom_id: selectedClassroomId,
          page: 1,
          page_size: 100,
        },
      });
      const currentClass = classrooms.find((item) => item.id === selectedClassroomId);
      sizeBanner.textContent = `Lớp ${currentClass ? currentClass.name : ""} · Sĩ số hiện tại: ${response.total}/${maxSize}`;
      clearElement(rosterHost);
      rosterHost.appendChild(
        createDataTable({
          columns: [
            { label: "STT", numeric: true, render: (_row, idx) => String(idx + 1) },
            { label: "Mã HS", key: "code" },
            { label: "Họ và tên", key: "name" },
            { label: "Giới tính", key: "gender" },
            {
              label: "Năm sinh",
              numeric: true,
              render: (row) => String(row.birth_date || "").slice(0, 4),
            },
            { label: "Địa chỉ", key: "address" },
          ],
          rows: response.items,
          emptyText: "Lớp học chưa có học sinh nào.",
        })
      );
    } catch (error) {
      clearElement(rosterHost);
      showToast(error.message, { isError: true });
    }
  }

  if (isManager()) {
    const studentSelect = createSelect({
      id: "enroll-student-select",
      name: "student_id",
      options: [{ value: "", label: "Đang tải danh sách học sinh..." }],
    });
    const targetClassSelect = createSelect({
      id: "enroll-class-select",
      name: "classroom_id",
      options: classrooms.map((item) => ({ value: item.id, label: item.name })),
      selectedValue: selectedClassroomId,
    });
    const enrollButton = createButton("Xếp / Chuyển lớp", {
      variant: "primary",
      type: "submit",
    });

    async function refreshStudentOptions() {
      try {
        const allStudents = await fetchAllYearStudents(yearId);
        clearElement(studentSelect);
        for (const student of allStudents) {
          const currentLabel = student.classroom_name
            ? `Đang ở ${student.classroom_name}`
            : "Chưa xếp lớp";
          studentSelect.appendChild(
            el("option", {
              value: String(student.id),
              text: `${student.code} — ${student.name} (${currentLabel})`,
            })
          );
        }
      } catch (error) {
        showToast(error.message, { isError: true });
      }
    }

    const enrollForm = el("form", { className: "toolbar" }, [
      createField({ id: "enroll-student-select", label: "Học sinh", input: studentSelect }),
      createField({ id: "enroll-class-select", label: "Lớp đích", input: targetClassSelect }),
      enrollButton,
    ]);

    bindFormSubmit(enrollForm, enrollButton, async (formData) => {
      const studentId = Number(formData.get("student_id"));
      const classroomId = Number(formData.get("classroom_id"));
      if (!studentId || !classroomId) {
        showToast("Vui lòng chọn học sinh và lớp đích.", { isError: true });
        return;
      }
      try {
        const result = await apiRequest("/enrollments", {
          method: "POST",
          body: { student_id: studentId, classroom_id: classroomId },
        });
        showToast(result.message);
        selectedClassroomId = classroomId;
        rosterClassSelect.value = String(classroomId);
        await Promise.all([refreshStudentOptions(), loadRoster()]);
      } catch (error) {
        showToast(error.message, { isError: true });
      }
    });

    container.appendChild(
      createCard({
        title: "Xếp lớp và Chuyển lớp (UC02)",
        description:
          "Hệ thống kiểm tra sĩ số tối đa QĐ2 và chỉ cho phép chuyển lớp khi học sinh chưa có điểm.",
        body: enrollForm,
      })
    );
    await refreshStudentOptions();
  }

  const rosterClassSelect = createSelect({
    id: "roster-class-select",
    name: "roster_classroom_id",
    options: classrooms.map((item) => ({ value: item.id, label: item.name })),
    selectedValue: selectedClassroomId,
    onChange: async (event) => {
      selectedClassroomId = Number(event.target.value);
      await loadRoster();
    },
  });

  const printButton = createButton("In danh sách BM2", {
    onClick: () => window.print(),
  });

  const toolbar = el("div", { className: "toolbar" }, [
    createField({ id: "roster-class-select", label: "Chọn lớp", input: rosterClassSelect }),
    el("div", { className: "toolbar-spacer" }, [printButton]),
  ]);

  container.appendChild(
    createCard({
      title: "Danh sách lớp học (BM2)",
      body: [toolbar, sizeBanner, rosterHost],
    })
  );

  await loadRoster();
}
