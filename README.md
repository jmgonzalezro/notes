# notes — mi cuaderno zk

Notas en markdown puro, editadas con **Neovim** (plugin `zk-nvim`), sincronizadas al móvil con **Syncthing** y publicadas en la web personal con **GitHub Actions**.

## Estructura

```
articulos/   artículos para la web (frontmatter publish: true/false)
notas/       notas sueltas, referencias, ideas
diario/      una nota por día (YYYY-MM-DD.md)
tools/       scripts de publicación
.zk/         configuración y plantillas de zk (va al repo)
```

## Requisitos

- `zk` (Arch: `sudo pacman -S zk`)
- Neovim ≥ 0.11 con el plugin `zk-nvim` (ya configurado en `~/.config/nvim`)
- Variable de entorno: `export ZK_NOTEBOOK_DIR="$HOME/notes"` (en `~/.bashrc`)

## Comandos CLI

```sh
zk new "Título"        # crear nota
zk daily               # abrir la nota de hoy (alias configurado)
zk edit --interactive  # buscar y editar con fzf
zk list                # listar notas
zk list --tag foo      # filtrar por tag
zk index               # reindexar tras cambios externos
```

## Atajos en Neovim

| Tecla | Acción |
|---|---|
| `<leader>zn` | Nueva nota (pregunta título) |
| `<leader>za` | Nuevo artículo en `articulos/` |
| `<leader>zd` | Nota del día |
| `<leader>zo` | Buscar entre notas (telescope) |
| `<leader>zf` | Buscar por texto (en visual: en la selección) |
| `<leader>zt` | Buscar por tags |
| `<leader>zb` | Backlinks de la nota actual (en nota) |
| `<leader>zl` | Enlaces salientes (en nota) |
| `<leader>zi` | Insertar enlace `[[...]]` |
| `<CR>` | Seguir el enlace bajo el cursor (en nota) |
| `gd` / `gr` / `K` | Ir al enlace / referencias / preview |

## Publicación

1. Escribe el artículo en `articulos/` (`zk new` desde ese directorio usa la plantilla con `publish: false`).
2. Cuando esté listo: cambia `publish: true` en el frontmatter.
3. Haz push a GitHub: la action recopila los artículos publicados en un artefacto.

> El paso de despliegue a la web se configura cuando se defina el stack del sitio
> (ver `.github/workflows/publish.yml`).

## Móvil

- **Syncthing-Fork** (F-Droid) sincroniza `~/notes` con el teléfono.
- **Obsidian** o **Markor** en Android para leer y editar: los archivos son markdown plano.
- `.stignore` evita sincronizar `.git/`, índices de zk y el workspace de Obsidian.

## Convenciones

- Enlaces: `[[ruta/sin-extension]]` o `[[id-slug]]` (estilo wiki, compatibles con Obsidian).
- Tags con `#hashtags` en el frontmatter o en el cuerpo.
- Artículos: frontmatter `title`, `date`, `tags`, `publish`.
