import { createButton, el } from "./dom.js";

export function createPager({ page, pageSize, total, onPageChange }) {
  const totalPages = Math.max(1, Math.ceil(total / pageSize));
  const summary = el("span", {
    text: `Trang ${page}/${totalPages} · Tổng ${total} bản ghi`,
  });

  const prevButton = createButton("Trang trước", {
    size: "sm",
    onClick: () => onPageChange(page - 1),
  });
  prevButton.disabled = page <= 1;

  const nextButton = createButton("Trang sau", {
    size: "sm",
    onClick: () => onPageChange(page + 1),
  });
  nextButton.disabled = page >= totalPages;

  return el("div", { className: "pager" }, [
    summary,
    el("div", { className: "btn-group" }, [prevButton, nextButton]),
  ]);
}
