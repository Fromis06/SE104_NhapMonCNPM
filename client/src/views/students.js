import { apiRequest } from "../api/client.js";
import { DEFAULT_PAGE_SIZE } from "../config.js";
import { clearElement, createButton, createCard, el, formatScore } from "../components/dom.js";
import { bindFormSubmit, createField, createSelect } from "../components/form.js";
import { createPager } from "../components/pager.js";
import { createDataTable } from "../components/table.js";
import { showToast } from "../components/toast.js";
import { getSelectedYearId, getTeacherClassrooms } from "../state/store.js";

export async function renderStudentsView(container) {
  clearElement(container);
  const yearId = getSelectedYearId();
  if (!yearId) {
    container.appendChild(
      createCard({
        title: "Tra cứu học sinh (BM3)",
        body: el("p", { text: "Chưa có năm học để tra cứu." }),
      })
    );
    return;
  }

  const classrooms = getTeacherClassrooms(yearId);
  const queryState = {
    search: "",
    classroomId: "",
    page: 1,
  };

  const searchInput = el("input", {
    id: "student-search-input",
    name: "search",
    type: "search",
    className: "text-input",
    placeholder: "Nhập mã học sinh hoặc họ tên...",
  });
  const classSelect = createSelect({
    id: "student-class-filter",
    name: "classroom_id",
    options: [
      { value: "", label: "Tất cả lớp trong phạm vi" },
      ...classrooms.map((item) => ({ value: item.id, label: item.name })),
    ],
  });
  const submitButton = createButton("Tra cứu", { variant: "primary", type: "submit" });

  const filterForm = el("form", { className: "toolbar" }, [
    createField({ id: "student-search-input", label: "Từ khóa", input: searchInput }),
    createField({ id: "student-class-filter", label: "Lớp học", input: classSelect }),
    submitButton,
  ]);

  const resultHost = el("div");

  async function loadStudents() {
    clearElement(resultHost);
    resultHost.appendChild(el("p", { className: "empty-state", text: "Đang tải danh sách..." }));

    try {
      const data = await apiRequest("/students", {
        query: {
          school_year_id: yearId,
          classroom_id: queryState.classroomId || undefined,
          search: queryState.search || undefined,
          page: queryState.page,
          page_size: DEFAULT_PAGE_SIZE,
        },
      });

      clearElement(resultHost);
      const offset = (data.page - 1) * data.page_size;
      const table = createDataTable({
        columns: [
          { label: "STT", numeric: true, render: (_row, idx) => String(offset + idx + 1) },
          { label: "Mã HS", key: "code" },
          { label: "Họ và tên", key: "name" },
          {
            label: "Lớp",
            render: (row) => row.classroom_name || "Chưa xếp lớp",
          },
          {
            label: "TB HK1",
            numeric: true,
            render: (row) => formatScore(row.semester_1),
          },
          {
            label: "TB HK2",
            numeric: true,
            render: (row) => formatScore(row.semester_2),
          },
          { label: "Giới tính", key: "gender" },
          { label: "Ngày sinh", key: "birth_date" },
          { label: "Email", key: "email" },
        ],
        rows: data.items,
        emptyText: "Không tìm thấy học sinh phù hợp.",
      });

      resultHost.appendChild(table);
      resultHost.appendChild(
        createPager({
          page: data.page,
          pageSize: data.page_size,
          total: data.total,
          onPageChange: async (nextPage) => {
            queryState.page = nextPage;
            await loadStudents();
          },
        })
      );
    } catch (error) {
      clearElement(resultHost);
      showToast(error.message, { isError: true });
    }
  }

  bindFormSubmit(filterForm, submitButton, async (formData) => {
    queryState.search = String(formData.get("search") || "").trim();
    queryState.classroomId = String(formData.get("classroom_id") || "");
    queryState.page = 1;
    await loadStudents();
  });

  container.appendChild(
    createCard({
      title: "Tra cứu học sinh (BM3)",
      description: "Điểm trung bình học kỳ chỉ hiển thị khi học sinh có đủ điểm mọi môn đang học.",
      body: [filterForm, resultHost],
    })
  );

  await loadStudents();
}
