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
zk new notas -t "Título" # crear nota en notas/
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

1. Escribe el artículo en `articulos/` (`<leader>za` o `zk new` desde ese
   directorio: la plantilla ya lleva `publish: false`).
2. Cuando esté listo: cambia a `publish: true` en el frontmatter.
3. `git push`: GitHub Actions lo transforma en post de la web y lo despliega.

Qué hace la action (`.github/workflows/publish.yml`):

- `tools/build_posts.py` genera un post por artículo publicado con frontmatter
  `title`, `date` y la marca `source: notes`.
- Resuelve los enlaces del cuaderno: `[[otro-artículo-publicado]]` se convierte
  en enlace real a `/posts/...`; los enlaces a notas no publicadas quedan como
  texto plano. El código entre ` ``` ` o `` ` `` se copia tal cual.
- Sincroniza con `personal_site/posts/`: añade/actualiza los publicados y
  **retira** los que dejen de tener `publish: true`. Nunca toca los posts
  escritos a mano (los distingue por la marca `source: notes`).
- Ejecuta tu `deploy.sh` (commit + push + subida a PythonAnywhere + recarga).

### Secrets necesarios (solo la primera vez)

En el repo `notes` → Settings → Secrets and variables → Actions:

| Secret | Valor |
|---|---|
| `WEB_REPO_TOKEN` | PAT de GitHub con permiso *Contents: read/write* sobre `personal_site` |
| `PA_USERNAME` | Tu usuario de PythonAnywhere (el de `.env`) |
| `PA_TOKEN` | Tu token de API de PythonAnywhere (el de `.env`) |

Opcionales como *variables* (no secrets): `PA_DOMAIN` y `PA_DIR` para saltar
el autodescubrimiento de `deploy.sh`.

### Probar sin push

```sh
python3 tools/build_posts.py --out dist            # solo transforma
python3 tools/build_posts.py --out dist --sync ../projects/personal_site/posts
```

## Móvil

- **Syncthing-Fork** (F-Droid) sincroniza `~/notes` con el teléfono.
- **Obsidian** o **Markor** en Android para leer y editar: los archivos son markdown plano.
- `.stignore` evita sincronizar `.git/`, índices de zk y el workspace de Obsidian.

## Convenciones

- Enlaces: `[[ruta/sin-extension]]` o `[[id-slug]]` (estilo wiki, compatibles con Obsidian).
- Tags con `#hashtags` en el frontmatter o en el cuerpo.
- Artículos: frontmatter `title`, `date`, `tags`, `publish`.
