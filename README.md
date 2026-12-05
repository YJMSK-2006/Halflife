<div align="center">

# ◐ Halflife

### Remember what matters. Review at the right time.

A free, privacy-conscious spaced-repetition flashcard app powered by two scheduling approaches: **Classic SM-2** and **Half-Life Regression**.

[**Open Halflife Cards**](https://halflife-cards.vercel.app)

</div>

<p align="center">
  <img src="docs/dashboard.png" width="820" alt="Halflife Cards dashboard with Tech and Dev Essentials and German A1 flashcard decks">
</p>

---

## What is Halflife?

Halflife is a spaced-repetition flashcard application designed to help you retain knowledge over time. Instead of asking you to repeatedly study everything, it schedules reviews around how memory fades.

It includes two schedulers:

- **Classic (SM-2):** the established spaced-repetition algorithm used by many flashcard applications.
- **Half-Life Regression (HLR):** a trained model based on the approach described by Settles and Meeder (ACL 2016). It estimates memory decay and predicts when a card should be reviewed.

Classic is the default scheduler. HLR is evaluated against the app's own review data and is only promoted when it demonstrates better performance.

## Highlights

| Feature | What it does |
|---|---|
| Guest mode | Start studying immediately without creating an account |
| Username accounts | Keep your progress across devices without providing an email address |
| Recovery code | Recover account access with a one-time code provided at sign-up |
| Two schedulers | Use SM-2 or compare it with Half-Life Regression |
| Review insights | See scheduler comparisons and the reasoning behind review dates |
| Starter decks | Begin with German A1 or Tech & Dev Essentials |
| CSV support | Import and export individual decks |
| Account export | Export your account data as JSON |
| Privacy controls | Opt out of sharing review logs used for model improvement |
| Account limits | Up to 50 decks and 20,000 cards per account |

## How the scheduling works

Memory becomes less reliable as time passes. Spaced repetition uses that idea to bring a flashcard back before you are likely to forget it.

**SM-2** adjusts the next review interval based on how you grade a card.

**Half-Life Regression** estimates how quickly a memory decays using review history and card-level information. The model is based on the research paper *A Trainable Spaced Repetition Model for Language Learning* by Settles and Meeder.

The app keeps SM-2 as the default because the current HLR model, trained on Duolingo learning traces, predicts recall more accurately but does not rank cards well enough to reduce review workload in the project's simulation. The model must earn promotion through evaluation on this app's own opt-in review data.

## Model evaluation

The reported evaluation uses held-out learners and focuses on reviews with at least one day between reviews (581,943 rows).

| Model | MAE on recall | Log-loss | AUC |
|---|---:|---:|---:|
| Leitner | 0.364 | 1.226 | 0.536 |
| SM-2 | 0.314 | 0.964 | 0.537 |
| Logistic regression | 0.177 | 0.325 | 0.605 |
| Half-Life Regression | 0.190 | 0.427 | 0.537 |

In a 90-day simulation tuned to 90% realized retention, SM-2 required 86 reviews per day, compared with 153 for the current HLR model. This is why SM-2 remains the default.

For methodology, calibration tables, ablations, and reproducibility details, see [`ml/REPORT.md`](ml/REPORT.md).

## Technology

- **Application:** Next.js 16, React, TypeScript
- **Database:** Neon Postgres
- **Database access:** Drizzle ORM
- **Authentication:** Better Auth
- **Model API:** FastAPI and NumPy
- **Machine learning:** Python training and evaluation pipeline
- **Testing:** Vitest, Pytest, Playwright, and axe
- **Deployment:** Vercel

## Project structure

```text
app/             Next.js App Router pages, route handlers, and cron endpoint
components/      Interactive UI components
lib/             Authentication, database queries, actions, and schedulers
api/             FastAPI prediction and scheduling endpoints
model/           Versioned model weights and parity fixtures
ml/              Data, training, evaluation, export, and retraining pipeline
content/         Starter deck data and deck-generation scripts
drizzle/         Database schema migrations
e2e/             Playwright end-to-end and accessibility tests
.github/         CI and scheduled model-retraining workflows
```

## Run locally

### Requirements

- Node.js 20+
- Python 3.12
- [uv](https://docs.astral.sh/uv/)
- A Neon Postgres database

### 1. Clone and install

```bash
git clone https://github.com/YJMSK-2006/Halflife.git
cd Halflife
npm install
```

### 2. Configure environment variables

Create `.env.local` from `.env.example` and provide your own values:

```env
DATABASE_URL=
BETTER_AUTH_SECRET=
CRON_SECRET=
BETTER_AUTH_URL=http://localhost:3000
```

Keep `.env.local` private. Never commit real credentials or secrets.

### 3. Set up the database

```bash
npm run db:migrate
```

### 4. Set up the Python environment

```bash
cd ml
uv sync
cd ..
```

### 5. Start the Python API

On macOS/Linux:

```bash
ml/.venv/bin/uvicorn api.index:app --port 8000
```

On Windows PowerShell:

```powershell
ml\.venv\Scripts\uvicorn.exe api.index:app --port 8000
```

### 6. Start the Next.js app

In another terminal:

```bash
npm run dev
```

Open [http://localhost:3000](http://localhost:3000).

## Quality checks

Run the application checks:

```bash
npm run typecheck
npm run lint
npm test
```

Run the Python checks:

```bash
cd ml
uv run ruff check . ../api
uv run pytest
```

Run the browser tests:

```bash
npx playwright install chromium
npm run e2e
```

The Playwright suite exercises the application against the configured database and verifies the TypeScript scheduling fallback.

## Model training and retraining

The training pipeline downloads the research dataset, trains the model, evaluates it, and exports versioned weights and parity fixtures.

```bash
cd ml
uv run python -m data.download
uv run python -m train configs/hlr_v1.yaml --name v1
uv run python -m evaluate --hlr runs/v1
uv run python -m export runs/v1 --version 1
```

A scheduled workflow can retrain using review logs from users who have opted in to sharing. The training pipeline uses review statistics and a hashed user identifier; it does not collect card text. A candidate model is evaluated before a pull request is opened. Production weights change only after the pull request is reviewed and merged.

## API endpoints

The Python service exposes:

| Endpoint | Purpose |
|---|---|
| `/api/py/predict` | Predict recall-related model outputs |
| `/api/py/schedule` | Calculate a model-based review schedule |
| `/api/py/model` | Return model information |
| `/api/py/health` | Health check |

The app gives the Python service a 1.5-second budget and falls back to the TypeScript HLR implementation if the service is unavailable.

## Privacy and data

- Guest accounts that remain inactive for 90 days are removed by a daily cron.
- Usernames and passwords are used for accounts; the app does not collect or send email.
- A recovery code is shown once at sign-up. Store it somewhere safe.
- Review-log sharing for model improvement is opt-in.
- Review-log training data excludes card text.
- Users can export account data as JSON and decks as CSV.

## Research and acknowledgements

The Half-Life Regression approach is based on:

> Settles, B. and Meeder, B. (2016). *A Trainable Spaced Repetition Model for Language Learning.* ACL 2016, pp. 1848–1858.

- [Research paper](https://doi.org/10.18653/v1/P16-1174)
- [Duolingo learning dataset](https://doi.org/10.7910/DVN/N8XJME) — CC BY-NC 4.0
- [Reference implementation](https://github.com/duolingo/halflife-regression) — MIT

The German A1 starter deck is based on FrequencyWords (OpenSubtitles), licensed under CC BY-SA 4.0. The Tech & Dev Essentials deck is MIT licensed.

See [`LICENSE`](LICENSE) and the About page for project credits and licence details.

---

<div align="center">

**Learn a little. Remember a lot.**

[Open Halflife Cards](https://halflife-cards.vercel.app)

</div>
