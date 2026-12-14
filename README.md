# Blogs

Source files for my technical blog posts — the Markdown, images, and the scripts used to generate figures and run experiments. Each post is published on one or more of: **Medium**, **Dev.to**, **Substack**, **Hashnode**, and **Hacker News**.

## Posts

| Date | Post | Folder | Read it on |
|------|------|--------|------------|
| 2026-12 | **Model Collapse: What Happens When AI Learns From AI** — train a model on its own output and it slowly forgets the rare and the unusual. | [`model_collapse_post/`](model_collapse_post/) | [Medium](https://rajitagrawal.medium.com/model-collapse-what-happens-when-ai-learns-from-ai-9de19160d528) · [Dev.to](https://dev.to/rajitagrawal/model-collapse-what-happens-when-ai-learns-from-ai-4p2e) |

<!-- Add new posts at the top of the table. Replace (#) with live links. -->

## Repository layout

```
Blogs/
├── <topic>_post/
│   ├── blog_<topic>.md      # the post (title / subtitle / tags header + body)
│   ├── thumbnail.png        # cover image
│   ├── PUBLISHED.md         # checklist of platforms + live links
│   ├── images/              # figures referenced from the post
│   └── scripts/             # code that generated the figures / experiments
├── _template/               # copy this to start a new post
└── tools/
    ├── offload.sh           # free local disk space for a published post
    └── restore.sh           # bring an offloaded post back
```

## Workflow

1. **New post:** `cp -r _template my_topic_post` and write.
2. **Publish:** post it on the platforms, tick each one in the folder's `PUBLISHED.md` with its link, copy the links into the table above, then commit and push.
3. **Offload locally:** once it's pushed, free the disk space:
   ```bash
   tools/offload.sh my_topic_post
   ```
   This uses `git sparse-checkout`, so the folder disappears from your machine but stays fully in the repo on GitHub, and git does **not** treat it as deleted. The script refuses to run if the folder has uncommitted or unpushed changes.
4. **Need it back?** `tools/restore.sh my_topic_post` (or `tools/restore.sh --all`).

## Running a post's scripts

Figures are generated with Python 3 (e.g. `numpy`, `matplotlib`). From inside the post folder:

```bash
python scripts/<script>.py
```

## License

© Arrkkkk. All rights reserved unless stated otherwise in a post folder.
