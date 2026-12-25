import { apiRequest } from "../api/client.js";
import { createButton, createCard, el } from "../components/dom.js";
import { bindFormSubmit, createField, createSelect } from "../components/form.js";
import { createDataTable } from "../components/table.js";
import { showToast } from "../components/toast.js";
import { getSelectedYearId, getYearClassrooms } from "../state/store.js";

export function buildClassroomsPanel({ onCatalogChanged }) {
  const yearId = getSelectedYearId();
  const classrooms = getYearClassrooms(yearId);

  const nameInput = el("input", {
    id: "new-class-name",
    name: "name",
    type: "text",
    maxlength: "20",
    placeholder: "Ví dụ: 10A5",
    required: true,
  });
  const levelSelect = createSelect({
    id: "new-class-level",
    name: "level",
    options: [
      { value: 10, label: "Khối 10" },
      { value: 11, label: "Khối 11" },
      { value: 12, label: "Khối 12" },
    ],
    selectedValue: 10,
  });
  const addButton = createButton("Thêm lớp", { variant: "primary", type: "submit" });

  const createForm = el("form", { className: "toolbar" }, [
    createField({ id: "new-class-name", label: "Tên lớp mới", input: nameInput }),
    createField({ id: "new-class-level", label: "Khối lớp", input: levelSelect }),
    addButton,
  ]);

  bindFormSubmit(createForm, addButton, async (formData) => {
    try {
      const created = await apiRequest("/classes", {
        method: "POST",
        body: {
          school_year_id: yearId,
          name: String(formData.get("name") || "").trim(),
          level: Number(formData.get("level")),
        },
      });
      createForm.reset();
      showToast(`Đã thêm lớp ${created.name}.`);
      await onCatalogChanged();
    } catch (error) {
      showToast(error.message, { isError: true });
    }
  });

  const table = createDataTable({
    columns: [
      { label: "Khối", numeric: true, render: (row) => `Khối ${row.level}` },
      {
        label: "Tên lớp",
        render: (row) => {
          const input = el("input", {
            type: "text",
            className: "text-input",
            maxlength: "20",
            value: row.name,
            "aria-label": `Tên lớp ${row.name}`,
          });
          row._nameInput = input;
          return input;
        },
      },
      {
        label: "Thao tác",
        render: (row) => {
          const saveBtn = createButton("Đổi tên", {
            variant: "secondary",
            size: "sm",
            onClick: async () => {
              saveBtn.disabled = true;
              try {
                await apiRequest(`/classes/${row.id}`, {
                  method: "PUT",
                  body: {
                    school_year_id: row.school_year_id,
                    name: row._nameInput.value.trim(),
                    level: row.level,
                  },
                });
                showToast("Đã cập nhật tên lớp.");
                await onCatalogChanged();
              } catch (error) {
                showToast(error.message, { isError: true });
              } finally {
                saveBtn.disabled = false;
              }
            },
          });

          const deleteBtn = createButton("Xóa", {
            variant: "danger",
            size: "sm",
            onClick: async () => {
              deleteBtn.disabled = true;
              try {
                const res = await apiRequest(`/classes/${row.id}`, { method: "DELETE" });
                showToast(res.message);
                await onCatalogChanged();
              } catch (error) {
                showToast(error.message, { isError: true });
              } finally {
                deleteBtn.disabled = false;
              }
            },
          });

          return el("div", { className: "btn-group" }, [saveBtn, deleteBtn]);
        },
      },
    ],
    rows: classrooms,
    emptyText: "Chưa có lớp học nào trong năm học này.",
  });

  return createCard({
    title: "Quản lý danh mục lớp học (QĐ2 / QĐ6)",
    description: "Chỉ xóa được lớp rỗng chưa có học sinh và chưa có phân công giảng dạy.",
    body: [createForm, table],
  });
}
