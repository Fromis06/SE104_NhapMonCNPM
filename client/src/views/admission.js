import { apiRequest } from "../api/client.js";
import { clearElement, createButton, createCard, el } from "../components/dom.js";
import { bindFormSubmit, createField, createSelect } from "../components/form.js";
import { showToast } from "../components/toast.js";
import { getSelectedYearId } from "../state/store.js";

export async function renderAdmissionView(container) {
  clearElement(container);
  const yearId = getSelectedYearId();
  if (!yearId) {
    container.appendChild(
      createCard({
        title: "Tiếp nhận học sinh (BM1)",
        body: el("p", { text: "Chưa chọn năm học để đối chiếu tuổi tiếp nhận." }),
      })
    );
    return;
  }

  let ruleBannerText = "Đang áp dụng quy định tiếp nhận hiện hành.";
  try {
    const rules = await apiRequest("/rules");
    ruleBannerText = `Quy định QĐ1 (v${rules.version}): Tuổi học sinh tính đến ngày nhập học của năm học phải từ ${rules.min_age} đến ${rules.max_age} tuổi.`;
  } catch (error) {
    showToast(error.message, { isError: true });
  }

  const codeInput = el("input", {
    id: "admit-code",
    name: "code",
    type: "text",
    maxlength: "20",
    placeholder: "Ví dụ: HS2601",
    required: true,
  });
  const nameInput = el("input", {
    id: "admit-name",
    name: "name",
    type: "text",
    maxlength: "120",
    placeholder: "Nguyễn Văn An",
    required: true,
  });
  const genderSelect = createSelect({
    id: "admit-gender",
    name: "gender",
    options: [
      { value: "Nam", label: "Nam" },
      { value: "Nữ", label: "Nữ" },
      { value: "Khác", label: "Khác" },
    ],
    selectedValue: "Nam",
  });
  const birthDateInput = el("input", {
    id: "admit-birth-date",
    name: "birth_date",
    type: "date",
    required: true,
  });
  const addressInput = el("input", {
    id: "admit-address",
    name: "address",
    type: "text",
    maxlength: "300",
    placeholder: "Phường Linh Trung, TP. Thủ Đức",
    required: true,
  });
  const emailInput = el("input", {
    id: "admit-email",
    name: "email",
    type: "email",
    maxlength: "150",
    placeholder: "hocsinh@truongthpt.edu.vn",
    required: true,
  });

  const errorBanner = el("p", {
    className: "form-error",
    role: "status",
    hidden: true,
  });
  const submitButton = createButton("Lưu hồ sơ học sinh", {
    variant: "primary",
    type: "submit",
  });

  const form = el("form", { className: "form-stack", novalidate: true }, [
    el("div", { className: "form-grid" }, [
      createField({ id: "admit-code", label: "Mã học sinh", input: codeInput }),
      createField({ id: "admit-name", label: "Họ và tên", input: nameInput }),
      createField({ id: "admit-gender", label: "Giới tính", input: genderSelect }),
      createField({ id: "admit-birth-date", label: "Ngày sinh", input: birthDateInput }),
      createField({ id: "admit-address", label: "Địa chỉ", input: addressInput }),
      createField({ id: "admit-email", label: "Email", input: emailInput }),
    ]),
    errorBanner,
    el("div", { className: "btn-group" }, [submitButton]),
  ]);

  bindFormSubmit(form, submitButton, async (formData) => {
    errorBanner.hidden = true;
    const payload = {
      code: String(formData.get("code") || "").trim(),
      name: String(formData.get("name") || "").trim(),
      gender: String(formData.get("gender") || "Nam"),
      birth_date: String(formData.get("birth_date") || ""),
      address: String(formData.get("address") || "").trim(),
      email: String(formData.get("email") || "").trim(),
      school_year_id: yearId,
    };

    try {
      const created = await apiRequest("/students", { method: "POST", body: payload });
      form.reset();
      showToast(`Đã tiếp nhận học sinh ${created.code} — ${created.name}.`);
    } catch (error) {
      errorBanner.textContent = error.message;
      errorBanner.hidden = false;
    }
  });

  container.appendChild(
    createCard({
      title: "Tiếp nhận hồ sơ học sinh mới (BM1)",
      description: "Thông tin hồ sơ được kiểm tra định dạng, tuổi QĐ1 và ghi nhật ký tự động.",
      body: [el("div", { className: "meta-banner", text: ruleBannerText }), form],
    })
  );
}
