// MyST plugin for the books:
// 1. Code cells labelled "lst-..." are numbered as listings, not as figures.
// 2. The numbers of the captions, which MyST writes in English ("Figure 1:"),
//    are written in Spanish ("Figura 1.").
// 3. In the PDF (Typst), each chapter is set in Spanish, so that Typst writes
//    "Figura", "Tabla" and "Listado" in the captions.

const words = { Figure: 'Figura', Table: 'Tabla', Program: 'Listado', Code: 'Listado', Equation: 'Ecuación' };

function visit(node, fn) {
  fn(node);
  (node.children || []).forEach((child) => visit(child, fn));
}

const listingsTransform = {
  name: 'code-listings',
  stage: 'document',
  plugin: () => (tree) => {
    visit(tree, (node) => {
      if (node.type === 'container' && (node.identifier || '').startsWith('lst-')) node.kind = 'code';
    });
  },
};

const typstLanguageTransform = {
  name: 'typst-spanish',
  stage: 'document',
  plugin: () => (tree) => {
    // a raw node with Typst code is written only in the PDF; the web page ignores it.
    // MyST gives each figure an English supplement ("Figure"), so captions translate it.
    const typst = [
      '#set text(lang: "es")',
      '#set figure.caption(separator: [. ])',
      '#show figure.caption: it => { show "Figure": "Figura"; show "Table": "Tabla"; show "Program": "Listado"; it }',
    ];
    tree.children.unshift({ type: 'raw', typst: typst.join('\n') + '\n\n' });
  },
};

const captionsTransform = {
  name: 'spanish-captions',
  stage: 'project',
  plugin: () => (tree) => {
    visit(tree, (node) => {
      if (node.type !== 'captionNumber') return;
      visit(node, (child) => {
        if (child.type !== 'text') return;
        child.value = child.value
          .replace(/^(Figure|Table|Program|Code|Equation)/, (word) => words[word])
          .replace(/:$/, '.');
      });
    });
  },
};

export default { name: 'Spanish captions', transforms: [listingsTransform, typstLanguageTransform, captionsTransform] };
