# SQLFormat

Client-side SQL formatter and multi-dialect beautifier for the browser.

**Live:** [https://sqlformat.othrys.be](https://sqlformat.othrys.be)

## How it works

SQLFormat runs entirely in your browser. Your SQL is formatted locally on your device—nothing is uploaded to a server. No account is required. The app does not use tracking cookies.

## Run locally

```bash
git clone https://github.com/vtcbelgium/sqlformat.git
cd sqlformat
npm install
npm run dev
```

Open the URL shown by the dev server (typically `http://localhost:5173`). To produce a production build:

```bash
npm run build
npm run preview
```