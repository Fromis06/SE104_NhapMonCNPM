import { apiRequest } from "../api/client.js";
import { clearElement, createButton, createCard, el } from "../components/dom.js";
import { bindFormSubmit, createField } from "../components/form.js";
import { showToast } from "../components/toast.js";
import { buildClassroomsPanel } from "./classroom_panel.js";
import { buildSubjectsPanel } from "./subject_panel.js";

export async function renderRulesView(container, { onCatalogChanged }) {
  clearElement(container);

  let rules;
  try {
    rules = await apiRequest("/rules");
  } catch (error) {
    showToast(error.message, { isError: true });
    return;
  }

  let currentVersion = rules.version;
  const versionBadge = el("span", {
    className: "badge badge-warning",
    text: `Phiên bản v${currentVersion}`,
  });

  const minAgeInput = el("input", {
    id: "rule-min-age",
    name: "min_age",
    type: "number",
    min: "1",
    max: "100",
    value: rules.min_age,
    required: true,
  });
  const maxAgeInput = el("input", {
    id: "rule-max-age",
    name: "max_age",
    type: "number",
    min: "1",
    max: "100",
    value: rules.max_age,
    required: true,
  });
  const maxSizeInput = el("input", {
    id: "rule-max-size",
    name: "max_size",
    type: "number",
    min: "1",
    max: "1000",
    value: rules.max_size,
    required: true,
  });
  const passScoreInput = el("input", {
    id: "rule-pass-score",
    name: "pass_score",
    type: "number",
    step: "0.01",
    min: "0",
    max: "10",
    value: rules.pass_score,
    required: true,
  });

  const errorBanner = el("p", {
    className: "form-error",
    role: "status",
    hidden: true,
  });
  const submitButton = createButton("Lưu tham số quy định", {
    variant: "primary",
    type: "submit",
  });

  const rulesForm = el("form", { className: "form-stack", novalidate: true }, [
    el("div", { className: "form-grid" }, [
      createField({ id: "rule-min-age", label: "Tuổi tối thiểu (QĐ1)", input: minAgeInput }),
      createField({ id: "rule-max-age", label: "Tuổi tối đa (QĐ1)", input: maxAgeInput }),
      createField({ id: "rule-max-size", label: "Sĩ số tối đa (QĐ2)", input: maxSizeInput }),
      createField({ id: "rule-pass-score", label: "Điểm đạt môn (QĐ5)", input: passScoreInput }),
    ]),
    errorBanner,
    el("div", { className: "btn-group" }, [submitButton]),
  ]);

  bindFormSubmit(rulesForm, submitButton, async (formData) => {
    errorBanner.hidden = true;
    try {
      const updated = await apiRequest("/rules", {
        method: "PUT",
        body: {
          min_age: Number(formData.get("min_age")),
          max_age: Number(formData.get("max_age")),
          max_size: Number(formData.get("max_size")),
          pass_score: String(formData.get("pass_score") || "").trim(),
          version: currentVersion,
        },
      });
      currentVersion = updated.version;
      versionBadge.textContent = `Phiên bản v${currentVersion}`;
      showToast(`Đã cập nhật quy định lên phiên bản v${currentVersion}.`);
    } catch (error) {
      errorBanner.textContent = error.message;
      errorBanner.hidden = false;
    }
  });

  container.appendChild(
    createCard({
      title: "Thay đổi tham số quy định (QĐ6)",
      description: "Sử dụng khóa lạc quan theo số phiên bản (version) để tránh ghi đè đồng thời.",
      actions: versionBadge,
      body: rulesForm,
    })
  );

  container.appendChild(
    el("div", { className: "grid-2" }, [
      buildClassroomsPanel({ onCatalogChanged }),
      buildSubjectsPanel({ onCatalogChanged }),
    ])
  );
}
