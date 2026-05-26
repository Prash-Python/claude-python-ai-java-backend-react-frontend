# React Frontend

Vite + React 18. Single-page chat UI.

## Layout

```
frontend/
  package.json
  vite.config.js
  index.html
  Dockerfile
  nginx.conf
  src/
    main.jsx     React root
    App.jsx      chat UI + slot sidebar
    styles.css   dark theme
```

## What the UI does

- Generates a random `sessionId` on first mount and keeps it for the page lifetime. Refreshing the tab starts a brand new conversation.
- Maintains a `messages` array (each entry is `{ from: 'user' | 'agent', text }`) rendered as bubbles in the messages pane.
- On send, posts `{ sessionId, message }` to `${VITE_BACKEND_URL}/api/chat`. The reply text is appended as an `agent` bubble.
- A right-hand sidebar always shows the current slot snapshot returned by the agent service so the user can see exactly what has been understood so far.
- Pressing `Enter` sends. `Shift+Enter` is reserved (currently behaves like Enter since the input is a single line).
- The send button and input are disabled while a request is in flight.

## Environment

| Variable             | Default                  | Notes |
|----------------------|--------------------------|-------|
| `VITE_BACKEND_URL`   | `http://localhost:8080`  | Baked in at build time by Vite. |

When building the Docker image, pass it as a build arg (compose already does this):

```bash
docker build --build-arg VITE_BACKEND_URL=https://api.example.com -t airline-frontend ./frontend
```

## Build & run

```bash
cd frontend
npm install
npm run dev    # http://localhost:3000, talks to http://localhost:8080
```

For a production build:

```bash
npm run build           # produces dist/
npm run preview         # static preview on :3000
```

The Docker image runs `vite build` then serves `dist/` with nginx on port 3000.
