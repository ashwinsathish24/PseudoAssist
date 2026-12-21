import mermaid from "https://cdn.jsdelivr.net/npm/mermaid@11/dist/mermaid.esm.min.mjs";

const darkQuery = window.matchMedia("(prefers-color-scheme: dark)");
const rawMermaid = document.getElementById("mermaid-source")?.textContent?.trim() || "";

async function renderDiagram() {
  const el = document.getElementById("mermaid-source");
  if (!el || !rawMermaid) return;
  el.removeAttribute("data-processed");
  el.textContent = rawMermaid;
  mermaid.initialize({
    startOnLoad: false,
    theme: darkQuery.matches ? "dark" : "default",
    securityLevel: "loose",
  });
  await mermaid.run({ nodes: [el] });
}

darkQuery.addEventListener("change", () => {
  renderDiagram();
});

const copyBtn = document.getElementById("copy-mermaid");
if (copyBtn) {
  copyBtn.addEventListener("click", async () => {
    try {
      await navigator.clipboard.writeText(rawMermaid);
      copyBtn.textContent = "Copied";
      setTimeout(() => {
        copyBtn.textContent = "Copy Mermaid";
      }, 1500);
    } catch {
      copyBtn.textContent = "Copy failed";
    }
  });
}

renderDiagram();
