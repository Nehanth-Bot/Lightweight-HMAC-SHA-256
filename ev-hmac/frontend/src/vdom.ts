/**
 * Lightweight TypeScript Virtual DOM & Reactive State Engine
 * Enables native TSX component rendering with zero external library overhead.
 */

export interface VNode {
  tag: string | ((props: any) => VNode | null);
  props: Record<string, any>;
  children: any[];
}

export function h(
  tag: any,
  props: Record<string, any> | null,
  ...children: any[]
): VNode {
  return {
    tag,
    props: props || {},
    children: children.flat(Infinity).filter(
      (c) => c !== null && c !== undefined && c !== false
    ),
  };
}

export const Fragment = (props: { children?: any }) => props.children;

const SVG_TAGS = new Set([
  "svg",
  "path",
  "polyline",
  "line",
  "rect",
  "circle",
  "polygon",
  "ellipse",
  "g",
  "text",
]);

export function createDOMNode(vnode: any): Node {
  if (typeof vnode === "string" || typeof vnode === "number") {
    return document.createTextNode(String(vnode));
  }

  if (!vnode || typeof vnode !== "object") {
    return document.createTextNode("");
  }

  // Functional Component
  if (typeof vnode.tag === "function") {
    const rendered = vnode.tag({ ...vnode.props, children: vnode.children });
    return createDOMNode(rendered);
  }

  const isSvg = SVG_TAGS.has(vnode.tag);
  const element = isSvg
    ? document.createElementNS("http://www.w3.org/2000/svg", vnode.tag)
    : document.createElement(vnode.tag);

  // Apply Props / Attributes / Event Listeners
  if (vnode.props) {
    for (const [key, val] of Object.entries(vnode.props)) {
      if (val === undefined || val === null || val === false) continue;

      if (key.startsWith("on") && typeof val === "function") {
        const eventName = key.slice(2).toLowerCase();
        element.addEventListener(eventName, val as EventListener);
      } else if (key === "className" || key === "class") {
        if (isSvg) {
          element.setAttribute("class", String(val));
        } else {
          (element as HTMLElement).className = String(val);
        }
      } else if (key === "style" && typeof val === "object") {
        Object.assign((element as HTMLElement).style, val);
      } else if (key === "value" && ("value" in element)) {
        (element as any).value = val;
      } else {
        element.setAttribute(key, String(val));
      }
    }
  }

  // Append Children
  for (const child of vnode.children) {
    if (child !== null && child !== undefined && child !== false) {
      element.appendChild(createDOMNode(child));
    }
  }

  return element;
}

export function mountApp(rootElement: HTMLElement, renderFn: () => VNode): () => void {
  function update() {
    const vdom = renderFn();
    const dom = createDOMNode(vdom);
    rootElement.innerHTML = "";
    rootElement.appendChild(dom);
  }

  update();
  return update;
}
