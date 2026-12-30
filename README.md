<a href="https://github.com/affan-jamal/opspulse/blob/main/src/opspulse/sync.py"><picture><source media="(max-width: 600px) and (prefers-color-scheme: dark)" srcset="name/phone-dark.svg"><source media="(max-width: 600px)" srcset="name/phone-light.svg"><source media="(prefers-color-scheme: dark)" srcset="name/wide-dark.svg"><img src="name/wide-light.svg" width="100%" alt="Affan Jamal"></picture></a>

<p align="center">
  <b>Associate Software Engineer at Fegno Technologies.</b><br>
  I build backends, APIs and enterprise integrations with Python, FastAPI, Django and PostgreSQL — and the React front ends on top of them.
</p>

<p align="center">
  <a href="https://affan-jamal.netlify.app"><img src="https://img.shields.io/badge/Portfolio-1f2328?style=flat-square&logo=safari&logoColor=white" alt="Portfolio"></a>
  <a href="https://linkedin.com/in/affan-jamal"><img src="https://img.shields.io/badge/LinkedIn-0A66C2?style=flat-square&logo=linkedin&logoColor=white" alt="LinkedIn"></a>
  <a href="mailto:affanjamal.c@gmail.com"><img src="https://img.shields.io/badge/Email-affanjamal.c%40gmail.com-1f2328?style=flat-square&logo=gmail&logoColor=white" alt="Email"></a>
</p>

<br>

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="diagrams/architecture-dark.svg">
  <img src="diagrams/architecture-light.svg" width="100%" alt="System architecture showing External Systems (SAP, Microsoft Graph, Zoho, SMTP/IMAP) flowing into FastAPI/Django and Celery/Redis, PostgreSQL and Integrity Layer, and React/Next.js product UI">
</picture>

<br>

## Open Source

<sub>The code running through my name above is from <b>OpsPulse</b>. Click any preview to explore the repo.</sub>

<table>
<tr>
<td width="50%" valign="top">
  <a href="https://github.com/affan-jamal/PortHolder">
    <img src="https://raw.githubusercontent.com/affan-jamal/PortHolder/main/docs/demo.gif" width="100%" alt="PortHolder demo">
  </a>
  <br>
  <a href="https://github.com/affan-jamal/PortHolder"><b>PortHolder</b></a> · <sub>Desktop utility</sub><br>
  Shows which program is holding a file, drive, camera or port, and closes it. 1 MB, offline, Windows &amp; early Mac edition.<br>
  <sub><code>Rust</code> · <code>Win32</code> · <code>v0.6.2</code></sub>
</td>
<td width="50%" valign="top">
  <a href="https://github.com/affan-jamal/opspulse">
    <img src="https://raw.githubusercontent.com/affan-jamal/opspulse/main/docs/page.png" width="100%" alt="OpsPulse live proof page">
  </a>
  <br>
  <a href="https://github.com/affan-jamal/opspulse"><b>OpsPulse</b></a> · <sub>Reliable order sync</sub><br>
  Keeps two order lists exact through crashes, outages and silent edits. Tested with 99,441 real orders and 100 forced kills.<br>
  <sub><code>Python</code> · <code>FastAPI</code> · <code>PostgreSQL</code></sub>
</td>
</tr>
<tr>
<td width="50%" valign="top">
  <a href="https://github.com/affan-jamal/linguoscope">
    <img src="https://raw.githubusercontent.com/affan-jamal/linguoscope/main/docs/demo.webp" width="100%" alt="Linguoscope ASL demo">
  </a>
  <br>
  <a href="https://github.com/affan-jamal/linguoscope"><b>Linguoscope</b></a> · <sub>University project, rebuilt</sub><br>
  Reads American Sign Language letters from a webcam via 21 hand landmarks and four ONNX models, then speaks them aloud.<br>
  <sub><code>FastAPI</code> · <code>MediaPipe</code> · <code>ONNX Runtime</code></sub>
</td>
<td width="50%" valign="top">
  <a href="https://github.com/affan-jamal/Cognivue">
    <img src="https://raw.githubusercontent.com/affan-jamal/Cognivue/main/docs/demo.webp" width="100%" alt="Cognivue drowsiness warning demo">
  </a>
  <br>
  <a href="https://github.com/affan-jamal/Cognivue"><b>Cognivue</b></a> · <sub>University project, rebuilt</sub><br>
  Monitors 478 facial points through a webcam and warns when a driver's eyes stay closed. Student project, not a safety device.<br>
  <sub><code>FastAPI</code> · <code>MediaPipe</code> · <code>Docker</code></sub>
</td>
</tr>
</table>

<br>

## Inside OpsPulse

```mermaid
flowchart LR
    S["Shop API"] -->|paginated fetch| Y["Idempotent Sync"]
    Y -->|checksum & diff| R["Compare & Repair"]
    R -->|atomic commit| D[("PostgreSQL")]
    D -->|stale-read check| G["Freshness Gate"]
```

<div align="center">

| **99,441** | **100** | **172** | **0** |
|:---:|:---:|:---:|:---:|
| <sub>Real Olist orders synced</sub> | <sub>Forced process kills</sub> | <sub>Simulated shop failures</sub> | <sub>Wrong rows at the end</sub> |

</div>

<br>

## Selected Work

<sub>Production code is private — each card opens its write-up on my portfolio.</sub>

<table>
<tr>
<td width="50%" valign="top">
  <a href="https://affan-jamal.netlify.app/#finch"><b>Finch Reward</b></a><br>
  <sub>LOYALTY PLATFORM</sub><br><br>
  APIs and background jobs that turn SAP invoices into loyalty points, handling cooldowns, expiry and notifications.<br>
  <sub><code>Python</code> · <code>FastAPI</code> · <code>Celery</code> · <code>PostgreSQL</code></sub>
</td>
<td width="50%" valign="top">
  <a href="https://affan-jamal.netlify.app/#tickets"><b>Ticket Management</b></a><br>
  <sub>SUPPORT DESK</sub><br><br>
  Ticket workflows, role-based access, and tickets created straight from incoming email via Microsoft Graph.<br>
  <sub><code>Python</code> · <code>FastAPI</code> · <code>Celery</code> · <code>Microsoft Graph</code></sub>
</td>
</tr>
<tr>
<td width="50%" valign="top">
  <a href="https://affan-jamal.netlify.app/#medibook"><b>Medibook</b></a><br>
  <sub>HEALTHCARE BOOKING</sub><br><br>
  Customer, practitioner and admin portals with timezone-safe scheduling and protection against double bookings.<br>
  <sub><code>Next.js</code> · <code>TypeScript</code> · <code>PostgreSQL</code></sub>
</td>
<td width="50%" valign="top">
  <a href="https://affan-jamal.netlify.app/#tapito"><b>Tapito</b></a><br>
  <sub>REVENUE INTELLIGENCE</sub><br><br>
  Most of a new React application with over 80 screens, replacing a legacy Django dashboard.<br>
  <sub><code>React</code> · <code>TypeScript</code> · <code>Playwright</code></sub>
</td>
</tr>
</table>

<br>

## Experience & Education

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="diagrams/timeline-dark.svg">
  <img src="diagrams/timeline-light.svg" width="100%" alt="Timeline: 2021-2025 B.E. Computer Science at VTU, Jan-May 2025 AI Data Scientist at CIODS Yenepoya University, 2026-Now Associate Software Engineer at Fegno Technologies">
</picture>

<br>

## Stack by Layer

| Layer | Tools |
|---|---|
| **Backend** | ![Python](https://img.shields.io/badge/Python-24292f?style=flat-square&logo=python&logoColor=white) ![FastAPI](https://img.shields.io/badge/FastAPI-24292f?style=flat-square&logo=fastapi&logoColor=white) ![Django](https://img.shields.io/badge/Django-24292f?style=flat-square&logo=django&logoColor=white) ![SQLAlchemy](https://img.shields.io/badge/SQLAlchemy-24292f?style=flat-square&logo=sqlalchemy&logoColor=white) ![Celery](https://img.shields.io/badge/Celery-24292f?style=flat-square&logo=celery&logoColor=white) ![Redis](https://img.shields.io/badge/Redis-24292f?style=flat-square&logo=redis&logoColor=white) |
| **Integrations** | `REST APIs` · `SAP` · `Microsoft Graph` · `Zoho` · `OAuth2` · `JWT` · `SMTP / IMAP` |
| **Front end** | ![TypeScript](https://img.shields.io/badge/TypeScript-24292f?style=flat-square&logo=typescript&logoColor=white) ![React](https://img.shields.io/badge/React-24292f?style=flat-square&logo=react&logoColor=white) ![Next.js](https://img.shields.io/badge/Next.js-24292f?style=flat-square&logo=nextdotjs&logoColor=white) |
| **Data** | ![PostgreSQL](https://img.shields.io/badge/PostgreSQL-24292f?style=flat-square&logo=postgresql&logoColor=white) ![MySQL](https://img.shields.io/badge/MySQL-24292f?style=flat-square&logo=mysql&logoColor=white) ![Pandas](https://img.shields.io/badge/Pandas-24292f?style=flat-square&logo=pandas&logoColor=white) ![scikit-learn](https://img.shields.io/badge/scikit--learn-24292f?style=flat-square&logo=scikitlearn&logoColor=white) |
| **Testing & Delivery** | ![Playwright](https://img.shields.io/badge/Playwright-24292f?style=flat-square&logo=playwright&logoColor=white) ![Vitest](https://img.shields.io/badge/Vitest-24292f?style=flat-square&logo=vitest&logoColor=white) ![Docker](https://img.shields.io/badge/Docker-24292f?style=flat-square&logo=docker&logoColor=white) ![Git](https://img.shields.io/badge/Git-24292f?style=flat-square&logo=git&logoColor=white) |

<br>

<p align="center">
  <sub><a href="https://affan-jamal.netlify.app">Portfolio</a> · <a href="https://linkedin.com/in/affan-jamal">LinkedIn</a> · <a href="mailto:affanjamal.c@gmail.com">affanjamal.c@gmail.com</a></sub>
</p>
