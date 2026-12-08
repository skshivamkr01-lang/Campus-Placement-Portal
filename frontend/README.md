# Frontend — Vue 3 + Vite

The single-page app of the Placement Portal. See the [main README](../README.md) for the project
overview and the full list of pages, and [RUN_LOCALLY.md](../RUN_LOCALLY.md) for setup.

```bash
npm install
npm run dev       # http://localhost:5173  (the backend must run on http://localhost:5000)
npm run build     # production build in dist/
```

The backend URL defaults to `http://localhost:5000`. To change it, set `VITE_API_URL`
(see `src/services/api.js`).
