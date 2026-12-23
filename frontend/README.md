# Customer Retention Frontend

Next.js interface for the FastAPI churn prediction service.

## Local development

Run the backend on port 8000, then run the following from this directory.

```sh
npm ci
npm run dev
```

Open http://localhost:3000. Set `NEXT_PUBLIC_API_URL` in `.env.local` to override the default `http://localhost:8000/api/v1`.

## Render

The repository root contains `render.yaml` for the frontend and backend web services. Use the Blueprint from the repository branch containing V2. Set `NEXT_PUBLIC_API_URL` to the backend's public URL with `/api/v1` appended before building the frontend. Rebuild after changing this value because Next.js includes it in the browser bundle.

See the root README for deployment and verification steps.
