# LithoQuant Website

<p align="center">
  <img src="assets/images/branding/logo.svg" alt="LithoQuant" width="220" />
  <br />
  <em>Well log interpretation, from petrophysics to geomechanics, in one desktop application</em>
</p>

The public website for LithoQuant. It presents the software as a product page: large type,
full-width screenshots from the current release, two short films, and plain sections for
petrophysics, geomechanics, rock physics and seismic, machine learning, the AI agent,
what's new, and editions.

![LithoQuant 2.3.0 main window](assets/images/app/hero.jpg)

## Preview

Run locally and open `http://localhost:8000`:

```bash
bash scripts/start-server.sh
```

No build step is required. Any static server works.

## Pages

| Page | What it holds |
|---|---|
| `index.html` | The product page: hero, highlights carousel, film, feature sections, AI agent (film and example conversations), what's new, editions and specs |
| `news.html` | Newsroom: releases, previews and events |
| `gallery.html` | Event photos |
| `developer.html` | Team, advisors, past contributors and partners |

## Structure

```text
Web-LithoQuant/
├── index.html, news.html, gallery.html, developer.html
├── assets/
│   ├── css/site.css        # the only stylesheet
│   ├── js/site.js          # nav, carousel, films, agent conversation, lightbox, team tabs
│   └── images/
│       ├── app/            # screenshots and films of the application
│       ├── branding/       # logo, icon, course poster
│       ├── gallery/        # event photos
│       ├── partners/
│       └── team/
└── scripts/
    ├── start-server.sh / .bat
    └── capture/            # re-shoot screenshots and films from the application
```

## Screenshots and films

Everything in `assets/images/app/` comes from the application itself, not from mock-ups.

| File | Source |
|---|---|
| `hero.jpg`, `film.mp4`, `film-poster.jpg` | `scripts/capture/shoot_main.py`: the Teapot Dome well 62-TpX-11 project opened in the current build |
| `agent-film.mp4`, `agent-film-poster.jpg` | `scripts/capture/record_agent_film.py` then `render_agent_film.py`: a real AI agent session on the WELLGOOD-1 demo well (GR shale lines, then the neutron-density shale point), the agent calling LithoQuant's MCP tools in a thread while the window answers over the live link |
| `slides/geo`, `slides/rp`, `slides/tie` | the Geomechanics, Rock Physics and well tie capture scripts in the marketing folder, run on the current build through `scripts/capture/run_marketing_capture.py` (it answers the project unit question); Image Log, Model to Logs, Facies Probability, EEI and the synthetic seismogram come from the user manual figures |
| `slides/gas` | `scripts/capture/shoot_gwd.py`: every page of the GWD window on a field well's mud gas record (`GASFILE`, the well renamed WELL-A), with two zones of interest set on the richest gas. Normalised Gas, Recycled Gas and Drilling Energy stay empty on this well (no flow, ROP or inlet channels), so they are not on the site |
| `agent-pick.jpg`, `agent-confirm.jpg` | the user manual's agent pick script, re-run on the current build |
| `pickett.jpg` | `scripts/capture/shoot_pickett.py`: the Pickett page on WELLGOOD-1 with the Rw, m and n handles |
| the other screenshots | the user manual figures (`docs/user_manual/images/` in the LithoQuant repository), captured from the current UI |

When the UI changes, re-run the scripts. They need the LithoQuant repository and the
marketing data folder at the paths written at the top of each script, and `xvfb-run`:

```bash
# main window still and the depth-zoom film (frames to $FRAMES, then encode with ffmpeg)
OUT=shots FRAMES=frames PTX=/path/to/Teapot_62-TpX-11.ptx WW=1600 WH=900 \
  xvfb-run -a -s "-screen 0 3840x2160x24" python scripts/capture/shoot_main.py
ffmpeg -framerate 30 -i frames/f%04d.png -vf "scale=1600:-2,format=yuv420p" \
  -c:v libx264 -crf 22 -movflags +faststart assets/images/app/film.mp4

# AI agent film
SHOTS=agent HOME=$(mktemp -d) xvfb-run -a -s "-screen 0 1600x1000x24" \
  python scripts/capture/record_agent_film.py
python scripts/capture/render_agent_film.py agent agent/comp
ffmpeg -f concat -safe 0 -i agent/comp/list.txt -vf "fps=20,format=yuv420p" \
  -c:v libx264 -crf 26 -tune stillimage -movflags +faststart assets/images/app/agent-film.mp4
```

Use the LithoQuant Python environment (`conda activate litho`) for the capture scripts.

## Editing

* **Colours and type** are CSS variables at the top of `assets/css/site.css`.
* **Header and footer** are repeated in each page. Change all four pages together.
* **Features still in development** carry a small "Next update" label (`<span class="soon">`).
  Move an item from "Next update" to "Available now" in the What's New section when it ships.
* **On each release** set `latest_version` (and `released`) in `version.json`. The application's
  Help ▸ Check for Updates and its check at start read `https://update.lithoquant.com/version.json`
  and offer the update when `latest_version` is newer than the running build. `download_url` and
  `notes_url` are the links shown in its dialog. `vercel.json` caches the file for 5 minutes only.
* **Add a news story:** copy an `<article class="story">` block in `news.html`.
* **Add a page:** copy `gallery.html`, keep the header and footer, and add the URL to `sitemap.xml`.

## Guidelines

* Keep HTML semantic and accessible. Provide `alt` text and `aria-label` where needed.
* Images: `kebab-case`, JPEG for screenshots and photos, SVG for vectors, compressed before committing.
* No numbered step cards, stat tiles or coloured callout boxes. Let the screenshots carry the page.
* Do not use em dashes or middle dots as separators.
* Keep the tone concise, professional, and in English.

## Deployment

The site is static. Deploy the repository contents to any static host, such as GitHub Pages.
Keep `sitemap.xml` and `robots.txt` at the root.

## License

Copyright (c) 2024-2026 LithoQuant. All rights reserved. This website and its assets are proprietary.
