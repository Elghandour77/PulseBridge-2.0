// Build a plain Word report from a JSON spec written by m8_fill_folders.py.
//   node docx_from_spec.js spec.json out.docx
// Spec: {title, subtitle, blocks: [{h1}|{h2}|{p}|{bullets:[...]}|{table:{head:[...], rows:[[...]], widths:[...]}}|{img:{path, width}}]}
// Uses the docx package installed for the paper build (12_Paper_Draft/source/node_modules).
const fs = require("fs");
const path = require("path");
const docx = require(path.join(__dirname, "..", "..", "12_Paper_Draft", "source", "node_modules", "docx"));
const { Document, Packer, Paragraph, TextRun, Table, TableRow, TableCell, WidthType, ShadingType,
        HeadingLevel, ImageRun, LevelFormat, AlignmentType, BorderStyle } = docx;

const [, , specPath, outPath] = process.argv;
const spec = JSON.parse(fs.readFileSync(specPath, "utf8"));
const FONT = "Calibri";
const PAGE_W = 11906, MARGIN = 1134, TEXT_W = PAGE_W - 2 * MARGIN;   // A4, 2 cm margins

const run = (t, o = {}) => new TextRun({ text: String(t), font: FONT, size: o.size || 21, bold: o.bold, color: o.color });
const para = (t, o = {}) => new Paragraph({ children: [run(t, o)], spacing: { after: 100 } });

function table(t) {
  const n = t.head.length;
  const w = t.widths ? t.widths.map(x => Math.round(x * TEXT_W / t.widths.reduce((a, b) => a + b, 0)))
                     : Array(n).fill(Math.floor(TEXT_W / n));
  const cell = (txt, i, head) => new TableCell({
    width: { size: w[i], type: WidthType.DXA },
    shading: head ? { type: ShadingType.CLEAR, fill: "DCE6F0", color: "auto" } : undefined,
    margins: { top: 40, bottom: 40, left: 80, right: 80 },
    children: [new Paragraph({ children: [run(txt == null ? "" : txt, { size: 17, bold: head })] })],
  });
  return new Table({
    width: { size: w.reduce((a, b) => a + b, 0), type: WidthType.DXA }, columnWidths: w,
    rows: [new TableRow({ tableHeader: true, children: t.head.map((h, i) => cell(h, i, true)) }),
           ...t.rows.map(r => new TableRow({ children: r.map((c, i) => cell(c, i, false)) }))],
  });
}

const kids = [new Paragraph({ heading: HeadingLevel.TITLE, children: [run(spec.title, { size: 36, bold: true })] })];
if (spec.subtitle) kids.push(para(spec.subtitle, { color: "555555" }));
for (const b of spec.blocks) {
  if (b.h1) kids.push(new Paragraph({ heading: HeadingLevel.HEADING_1, children: [run(b.h1, { size: 28, bold: true })] }));
  else if (b.h2) kids.push(new Paragraph({ heading: HeadingLevel.HEADING_2, children: [run(b.h2, { size: 24, bold: true })] }));
  else if (b.p) kids.push(para(b.p));
  else if (b.bullets) b.bullets.forEach(x => kids.push(new Paragraph({ numbering: { reference: "dots", level: 0 }, children: [run(x)] })));
  else if (b.table) { kids.push(table(b.table)); kids.push(para("")); }
  else if (b.img) {
    const data = fs.readFileSync(b.img.path);
    const wpx = b.img.width || 620, hpx = Math.round(wpx * (b.img.ratio || 0.6));
    kids.push(new Paragraph({ alignment: AlignmentType.CENTER, children: [new ImageRun({ type: "png", data, transformation: { width: wpx, height: hpx } })] }));
    if (b.img.caption) kids.push(new Paragraph({ alignment: AlignmentType.CENTER, children: [run(b.img.caption, { size: 18, color: "555555" })] }));
  }
}

const doc = new Document({ creator: "PulseBridge team", lastModifiedBy: "PulseBridge team", title: spec.title || "PulseBridge report",
  styles: {
    default: { document: { run: { font: FONT, size: 21 } } },
    paragraphStyles: [
      { id: "Title", name: "Title", basedOn: "Normal", run: { font: FONT, size: 36, bold: true }, paragraph: { spacing: { before: 0, after: 120 }, keepNext: true } },
      { id: "Heading1", name: "Heading 1", basedOn: "Normal", next: "Normal", run: { font: FONT, size: 28, bold: true }, paragraph: { spacing: { before: 280, after: 120 }, keepNext: true, outlineLevel: 0 } },
      { id: "Heading2", name: "Heading 2", basedOn: "Normal", next: "Normal", run: { font: FONT, size: 24, bold: true }, paragraph: { spacing: { before: 200, after: 80 }, keepNext: true, outlineLevel: 1 } },
    ],
  },
  numbering: { config: [{ reference: "dots", levels: [{ level: 0, format: LevelFormat.BULLET, text: "•", alignment: AlignmentType.LEFT, style: { paragraph: { indent: { left: 360, hanging: 260 } } } }] }] },
  sections: [{ properties: { page: { size: { width: PAGE_W, height: 16838 }, margin: { top: MARGIN, bottom: MARGIN, left: MARGIN, right: MARGIN } } }, children: kids }],
});
Packer.toBuffer(doc).then(buf => { fs.writeFileSync(outPath, buf); console.log("wrote", outPath); });
