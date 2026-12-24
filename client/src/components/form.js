import { el } from "./dom.js";

export function createField({ id, label, input }) {
  return el("div", { className: "form-field" }, [el("label", { htmlFor: id, text: label }), input]);
}

export function createSelect({
  id,
  name,
  options,
  selectedValue = "",
  className = "select-input",
  onChange = null,
  ariaLabel = null,
}) {
  const select = el("select", {
    id,
    name,
    className,
    onChange,
    "aria-label": ariaLabel,
  });

  for (const option of options) {
    const optValue = String(option.value);
    select.appendChild(
      el("option", {
        value: optValue,
        text: option.label,
        selected: optValue === String(selectedValue),
      })
    );
  }
  return select;
}

export function bindFormSubmit(form, submitButton, handler) {
  form.addEventListener("submit", async (event) => {
    event.preventDefault();
    if (submitButton.disabled) {
      return;
    }
    submitButton.disabled = true;
    try {
      await handler(new FormData(form));
    } finally {
      submitButton.disabled = false;
    }
  });
}
