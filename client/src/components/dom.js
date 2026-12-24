export function $(selector, root = document) {
  return root.querySelector(selector);
}

export function clearElement(node) {
  while (node.firstChild) {
    node.removeChild(node.firstChild);
  }
}

export function el(tag, attrs = {}, children = []) {
  const node = document.createElement(tag);
  for (const [key, value] of Object.entries(attrs)) {
    if (value === undefined || value === null || value === false) {
      continue;
    }
    if (key === "className") {
      node.className = value;
    } else if (key === "text") {
      node.textContent = String(value);
    } else if (key === "dataset" && typeof value === "object") {
      for (const [dataKey, dataValue] of Object.entries(value)) {
        node.dataset[dataKey] = String(dataValue);
      }
    } else if (key.startsWith("on") && typeof value === "function") {
      node.addEventListener(key.slice(2).toLowerCase(), value);
    } else if (
      key === "disabled" ||
      key === "required" ||
      key === "selected" ||
      key === "checked"
    ) {
      node[key] = Boolean(value);
    } else if (key === "value" && (tag === "input" || tag === "select" || tag === "textarea")) {
      node.value = String(value);
    } else if (key === "htmlFor") {
      node.htmlFor = String(value);
    } else {
      node.setAttribute(key, String(value));
    }
  }

  const list = Array.isArray(children) ? children : [children];
  for (const child of list) {
    if (child === undefined || child === null || child === false) {
      continue;
    }
    if (child instanceof Node) {
      node.appendChild(child);
    } else {
      node.appendChild(document.createTextNode(String(child)));
    }
  }
  return node;
}

export function createButton(
  label,
  { variant = "secondary", size = "", type = "button", onClick } = {}
) {
  const classes = ["btn", `btn-${variant}`];
  if (size) {
    classes.push(`btn-${size}`);
  }
  return el("button", { type, className: classes.join(" "), text: label, onClick });
}

export function createCard({ title, description = "", actions = null, body = [] }) {
  const headerChildren = [
    el("div", {}, [
      el("h2", { className: "card-title", text: title }),
      description ? el("p", { className: "card-description", text: description }) : null,
    ]),
  ];
  if (actions) {
    headerChildren.push(actions);
  }
  const bodyItems = Array.isArray(body) ? body : [body];
  return el("section", { className: "card" }, [
    el("div", { className: "card-header" }, headerChildren),
    ...bodyItems,
  ]);
}

export function formatScore(value) {
  if (value === null || value === undefined || value === "") {
    return "—";
  }
  return String(value);
}

export function formatRate(value) {
  if (value === null || value === undefined || value === "") {
    return "Chưa đủ điểm";
  }
  return `${value}%`;
}
