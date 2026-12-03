---
title: "Cómo publicar artículos desde este cuaderno"
date: 2026-12-03
tags: [meta, tutorial]
publish: false
---

# Cómo publicar artículos desde este cuaderno

Ejemplo de artículo. Para publicarlo en la web, cambia `publish: false` por
`publish: true` en el frontmatter y haz push: GitHub Actions lo recopila.

## Pasos

1. Crear: `<leader>zn` dentro de `articulos/` (o `zk new --dir articulos "Título"`).
2. Escribir con enlaces a otras notas: [[bienvenida]].
3. Publicar: `publish: true` + `git push`.
