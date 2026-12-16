# Copilot

[![CI](https://github.com/warfield2016/seeker-copilot/actions/workflows/ci.yml/badge.svg)](https://github.com/warfield2016/seeker-copilot/actions/workflows/ci.yml)

Portfolio tracking and risk analysis for the Solana Seeker phone. **[Live on the Solana dApp Store](https://publish.solanamobile.com/dapp/com.seekerai.copilot)** · [Website](https://warfield2016.github.io/seeker-copilot/)

<img src="docs/app.webp" alt="Copilot showing a demo wallet with its allocation chart and analysis" width="300">

Connect a wallet and Copilot shows what you hold, where the risk is and why, and answers questions about it. Keys stay in the phone's Seed Vault. The app never sees them.

## How it works

```mermaid
flowchart LR
  A["Seeker app<br/>React Native, TypeScript"] -->|Mobile Wallet Adapter| V["Seed Vault<br/>holds the keys"]
  A -->|HTTPS| B["Backend<br/>FastAPI"]
  B --> R["RPC proxy<br/>method allowlist"] --> H["Helius"]
  B --> O["Orchestrator"]
  O --> X["Risk · Trends · Security<br/>run in parallel"] --> T["Recommendations"]
```

- **Risk is calculated, then explained.** Concentration (Herfindahl index), volatility, pool exposure and liquidation risk are plain arithmetic in [`risk_analyst.py`](backend/app/agents/risk_analyst.py). The language model adds a protocol rating and the explanation. If it fails, the calculated scores still work.
- **Three analysts run in parallel**, then a fourth step combines them, so waiting time is the slowest one and not the sum.
- **Staked SOL is recognised** for 10 liquid staking tokens, with current yields.

## Security choices

| Risk | What the app does |
|---|---|
| Leaked RPC key | The key stays on the server. The proxy accepts only the 9 read methods the app uses |
| Someone running up the AI bill | API key, per-client rate limit, 64 KB body limit, at most 50 tokens per request |
| Instructions hidden in a token's name | Names are stripped to plain characters before they reach the model |
| A model answer that sends users to a scam | Links and wallet addresses are removed from answers |
| Wrong wallet or amount | Every transaction is shown and approved in Seed Vault |

These rules are covered by the tests in [`backend/tests`](backend/tests).

## Run it

```bash
npm install
npm run web                 # demo wallet in the browser
npm run typecheck

cd backend
pip install -r requirements-dev.txt
pytest                      # no API keys needed
cp .env.example .env        # add your own keys
uvicorn app.main:app --port 8000
```

Needs Node 18+ and Python 3.11+. Wallet features need a Solana Mobile device.

## Project layout

```
src/screens        Connect, Portfolio, Copilot chat, Intel, Settings
src/services       wallet, prices, swaps, staking detection, API client
backend/app        FastAPI service: routes, agents, RPC proxy
backend/tests      API rules, risk maths, input and output cleaning
docs/              website, privacy policy and terms
```

## Limits

- This repository has version 1.0 of the app and its backend. The current version in the store is developed privately.
- The performance chart in this version uses simulated data, and says so on screen.
- The rate limiter keeps its counts in memory, so each server process counts separately.
- Scores and answers are information, not financial advice.

## License

MIT
