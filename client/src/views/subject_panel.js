import { apiRequest } from "../api/client.js";
import { createButton, createCard, el } from "../components/dom.js";
import { bindFormSubmit, createField } from "../components/form.js";
import { createDataTable } from "../components/table.js";
import { showToast } from "../components/toast.js";
import { store } from "../state/store.js";

export function buildSubjectsPanel({ onCatalogChanged }) {
  const nameInput = el("input", {
    id: "new-subject-name",
    name: "name",
    type: "text",
    maxlength: "80",
    placeholder: "Ví dụ: Tin học",
    required: true,
  });
  const addButton = createButton("Thêm môn học", { variant: "primary", type: "submit" });

  const createForm = el("form", { className: "toolbar" }, [
    createField({ id: "new-subject-name", label: "Tên môn học mới", input: nameInput }),
    addButton,
  ]);

  bindFormSubmit(createForm, addButton, async (formData) => {
    try {
      const created = await apiRequest("/subjects", {
        method: "POST",
        body: {
          name: String(formData.get("name") || "").trim(),
          is_active: true,
        },
      });
      createForm.reset();
      showToast(`Đã thêm môn ${created.name}.`);
      await onCatalogChanged();
    } catch (error) {
      showToast(error.message, { isError: true });
    }
  });

  const table = createDataTable({
    columns: [
      {
        label: "Tên môn học",
        render: (row) => {
          const input = el("input", {
            type: "text",
            className: "text-input",
            maxlength: "80",
            value: row.name,
            "aria-label": `Tên môn học ${row.name}`,
          });
          row._nameInput = input;
          return input;
        },
      },
      {
        label: "Trạng thái",
        render: (row) =>
          el("span", {
            className: row.is_active ? "badge badge-success" : "badge badge-muted",
            text: row.is_active ? "Đang sử dụng" : "Ngừng dùng",
          }),
      },
      {
        label: "Thao tác",
        render: (row) => {
          const renameBtn = createButton("Lưu tên", {
            variant: "secondary",
            size: "sm",
            onClick: async () => {
              renameBtn.disabled = true;
              try {
                await apiRequest(`/subjects/${row.id}`, {
                  method: "PUT",
                  body: {
                    name: row._nameInput.value.trim(),
                    is_active: row.is_active,
                  },
                });
                showToast("Đã cập nhật tên môn học.");
                await onCatalogChanged();
              } catch (error) {
                showToast(error.message, { isError: true });
              } finally {
                renameBtn.disabled = false;
              }
            },
          });

          const toggleBtn = createButton(row.is_active ? "Ngừng dùng" : "Mở lại", {
            variant: row.is_active ? "danger" : "primary",
            size: "sm",
            onClick: async () => {
              toggleBtn.disabled = true;
              try {
                await apiRequest(`/subjects/${row.id}`, {
                  method: "PUT",
                  body: {
                    name: row._nameInput.value.trim(),
                    is_active: !row.is_active,
                  },
                });
                showToast(
                  row.is_active
                    ? "Đã ngừng môn học (dữ liệu điểm cũ được bảo toàn)."
                    : "Đã kích hoạt lại môn học."
                );
                await onCatalogChanged();
              } catch (error) {
                showToast(error.message, { isError: true });
              } finally {
                toggleBtn.disabled = false;
              }
            },
          });

          return el("div", { className: "btn-group" }, [renameBtn, toggleBtn]);
        },
      },
    ],
    rows: store.catalog.subjects,
    emptyText: "Chưa có môn học nào.",
  });

  return createCard({
    title: "Quản lý danh mục môn học (QĐ4 / QĐ6)",
    description: "Ngừng dùng môn học sẽ chặn nhập điểm mới nhưng vẫn giữ nguyên điểm đã lưu.",
    body: [createForm, table],
  });
}
