# Little by Little

A quiet, tiny deadline tracker for the small things that are easy to lose track of. Add a task, give it an optional due date, and come back to one clear next step.

## Why this idea

Downloads, notes, and calendar reminders tend to scatter everyday deadlines across different places. Little by Little gives them one lightweight home, without turning a short list into a complicated productivity system.

## Features

- Add tasks with optional due dates
- See overdue items and tasks due today or tomorrow
- Mark tasks complete, filter the list, or clear completed tasks
- Automatically saves in your browser on your device
- Responsive layout, keyboard-friendly controls, and reduced-motion support
- No account, server, build step, or dependencies

## Run it

Open `index.html` in a modern browser. Your list is stored in that browser's local storage. It does not sync between devices. Clearing site data or using a private browsing session may remove the list.

## Publish with GitHub Pages

1. Create a GitHub repository and add these project files to its root.
2. In the repository, open **Settings → Pages**.
3. Under **Build and deployment**, choose **Deploy from a branch**, select `main` and `/ (root)`, then save.
4. GitHub will show the public site URL on the Pages settings screen after deployment.

## Project files

- `index.html` — page structure and accessible controls
- `style.css` — responsive visual design
- `app.js` — task behavior and local browser storage
- `LICENSE` — MIT license

## Privacy

Task titles and dates stay in this browser's local storage. There is no analytics or application server. Google Fonts is loaded from Google's font CDN when a network connection is available; the page falls back to system fonts otherwise.

## Next ideas

- Export and import a backup file
- Add a weekly view for upcoming deadlines
- Allow optional labels such as school, work, or home

## Challenge project

Built as a small first version for the Social Winter of Code community challenge: one everyday problem, one useful tool, kept intentionally small.
