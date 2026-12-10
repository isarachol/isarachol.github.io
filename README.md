# Isara (Tan) Cholaseuk — portfolio site

Static site (plain HTML, CSS and JavaScript, no build step) for GitHub Pages.

## Structure

```
index.html                  Home: title hero, highlights, skill stack, feedback loop, project postcards, education
research.html               SRC Lab (BU) and ARMs Lab (Stevens)
experience.html             Novelis, skills, education
about.html                  Personal: background, climbing, photography, mentoring
projects/index.html         Hands-on projects (BU, Stevens, self-directed), filterable by skill
projects/graduate.html      BU projects
projects/undergraduate.html Stevens projects
projects/self-directed.html Personal projects
assets/css/style.css        All styling
assets/js/main.js           Header/footer (menu lives here), lightbox, filters, links (email, LinkedIn, GitHub, resume)
assets/img/                 Web-sized images, built by tools/build_images.py
extra_from_site/            Source images saved from the old Google Site and GitHub READMEs
tools/                      Image build script, motor plot script and link checker
```

Each page sets `<html data-root="">` (top level) or `data-root="../"` (inside `projects/`), so the shared header links work from any folder.

## Preview locally

```bash
python3 -m http.server 8000
# open http://localhost:8000
```

## Common edits

- **Contact links / resume:** edit `LINKS` at the top of `assets/js/main.js`.
- **Menu:** edit `NAV` in `assets/js/main.js`.
- **Add a project:** copy an `<article class="project">` block in a `projects/*.html` page, then add a card to `projects/index.html` with `data-tags` from: `controls embedded mechanical modeling ros ml`.
- **Images:** add an entry to `IMAGES` in `tools/build_images.py`, then run
  `pip install pillow && python tools/build_images.py` (reads originals from `~/Documents/portfolio`).
- **Motor plots:** `pip install matplotlib numpy && python tools/plot_motor.py` (reads `tools/data/motor-torque-speed.csv`, a CSV export of the motor test sheet).
- **Cache:** after changing `assets/css/style.css` or `assets/js/main.js`, bump the `?v=` date on their links in every page so browsers load the new file.
- **Check links:** `python3 tools/check_links.py`

## Deploy on GitHub Pages

1. Create a repo named `isarachol.github.io` and push this folder to its `main` branch.
2. Repo Settings → Pages → Source: "Deploy from a branch", branch `main`, folder `/ (root)`.
3. The site is live at https://isarachol.github.io about a minute later; every push updates it.
