# qingxiamath.github.io

Source of <https://qingxiamath.github.io>. GitHub Pages builds it with Jekyll on every push to `master`; there is no build step of your own.

## Where things are

| To change | Edit |
|---|---|
| Publications (home page shows the first four) | `_data/publications.yml` |
| Home page bio, research interests, figure caption | `_pages/about.md` |
| Name, title, photo, email, profile links | `_config.yml` (the `author:` block) |
| CV | `_pages/cv.md` |
| Teaching | `_pages/teaching.md` |
| Misc links | `_pages/misc.md` |
| Top menu | `_data/navigation.yml` |
| Colours, fonts, layout | `assets/css/site.css` |

Page templates are in `_layouts/` and `_includes/`. The KTH seminar archive is in `_seminars/`.

To add a paper, copy an entry in `_data/publications.yml` and edit it. The file's header explains the fields. Entries without a journal show their arXiv identifier only.

A page can show LaTeX if its front matter has `math: true`.

The home-page figure is a computed wave field (`images/wave-*.webp`, lens outline in `_includes/wave-lens.svg`). `assets/js/wavefield.js` animates it; set `animate_figure: false` in `_pages/about.md` for a still image. The scripts that compute it, and the schematics on the research page, are in `tools/` (see `tools/README.md`); the website does not publish that folder.

## Preview locally (optional)

Needs Ruby 3 or later (the Ruby that ships with macOS is too old), then:

```bash
bundle install
bundle exec jekyll serve
```

and open <http://localhost:4000>.
