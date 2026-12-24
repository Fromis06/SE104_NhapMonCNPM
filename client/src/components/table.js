import { el } from "./dom.js";

export function createDataTable({ columns, rows, emptyText = "Không có dữ liệu phù hợp." }) {
  const theadRow = el(
    "tr",
    {},
    columns.map((column) =>
      el("th", {
        className: column.numeric ? "col-num" : "",
        text: column.label,
      })
    )
  );

  const tbody = el("tbody");
  if (!rows || rows.length === 0) {
    tbody.appendChild(
      el("tr", {}, [
        el("td", {
          colspan: String(columns.length),
          className: "empty-state",
          text: emptyText,
        }),
      ])
    );
  } else {
    rows.forEach((row, index) => {
      const cells = columns.map((column) => {
        const rendered =
          typeof column.render === "function" ? column.render(row, index) : row[column.key];
        return el(
          "td",
          { className: column.numeric ? "col-num" : "" },
          rendered === null || rendered === undefined || rendered === "" ? "—" : rendered
        );
      });
      tbody.appendChild(el("tr", {}, cells));
    });
  }

  return el("div", { className: "table-wrap" }, [
    el("table", { className: "data-table" }, [el("thead", {}, [theadRow]), tbody]),
  ]);
}
