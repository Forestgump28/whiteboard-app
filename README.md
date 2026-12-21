\# Interactive Whiteboard — AI-assisted learning companion



A child-facing Pygame whiteboard that evaluates handwritten work with a vision

model and reports the result to a parent dashboard — built to be the software

half of a low-cost classroom project for South African schools.



\## The problem we are trying to solve



Parents are busy. Teachers are stretched. A child doing homework alone gets

no feedback until someone looks at the page — which is often the next morning,

too late for the moment to matter. The early-learning gap is not caused by a

lack of teaching material; it is caused by the parent not being \*there\* in the

exact moment the child gets stuck.



We cannot make parents less busy. We can make them \*\*present in spirit\*\* —

aware of what their child did tonight, when they struggled, and what one small

thing to practice together over breakfast.



\## What the app does



\- A child writes on a whiteboard (math or English) and presses \*\*CAPTURE\*\*.

\- A vision model reads the handwriting and returns one of three verdicts —

&#x20; `\[OK]`, `\[WARN]`, `\[FAIL]` — plus a short explanation.

\- The device gives the child \*\*one simple signal\*\* — an LED: green for correct,

&#x20; red for wrong — and \*nothing more\*. No answers, no formulas, no corrections

&#x20; on the child's screen.

\- A long-press on CAPTURE sends a \*\*cry for help\*\* — this time with the image

&#x20; attached — to the parent dashboard and, optionally, to a teacher's inbox.

\- The parent dashboard shows today's attempts, accuracy, a 7-day trend, and

&#x20; each session as a card with the AI's note. Only help requests carry the

&#x20; picture.



\## Why only an LED, not the answer



This is a deliberate design decision, not a limitation. Three reasons:



\*\*1. A young child cannot read yet — but they can read a light.\*\*

For early learners, text feedback is a wall. A green light is universally

legible, language-free, and instantly understood. If the child can't read

"incorrect, try again", the message is lost. If they see red, they know:

\*not yet\*. If they see green, they know: \*I did it.\* The interface meets the

child where they actually are, not where an adult assumes they should be.



\*\*2. The light is a motivation, not a verdict.\*\*

The goal is for the child to \*want\* to see green again — and again. A red LED

is not a final answer; it is an invitation to try one more time. Children

learn persistence when the reward for getting it right is the same signal that

told them to keep going. The loop is "attempt → signal → attempt again", not

"attempt → answer → done". By never giving away the answer, the app creates

the space for the child to solve it themselves, which is the space where

learning actually happens.



\*\*3. It keeps the child off the open internet.\*\*

A tablet in a child's hand is a window to the whole internet. A whiteboard

with a single LED is not. The child interacts with a tool that \*looks\* like a

light and \*behaves\* like a light — nothing to navigate, nothing to click,

nothing to see that an adult didn't choose. This is the bridge between

supervised and unsupervised learning: the child can practice alone safely,

because the tool itself has no open surface to wander into.



And it protects the parent's role. If the app solved the problem, the child

would never need to ask anyone. If the app only says "not yet", the child

still has to think, and the parent still has a reason to sit down with them.

We are not replacing the teacher. We are giving the teacher and the parent the

two things they never have enough of: \*\*time\*\* and \*\*signal\*\*.



\## How this fits the bigger project



This repository is the \*\*software front half\*\* of a long-term project to

bring handwriting-based, AI-assisted learning to South African classrooms

without buying tablets.



\### Short term goal — the crumb simulator



The first version of the "device" lives inside \*\*crumb\*\*, an electronic

circuit-simulation app. The whiteboard app here talks to a small FastAPI

script (deployable on Render or Railway) that stores the current state of the

child's attempt: { "status": "idle" | "correct" | "wrong" }





Inside crumb, an ESP32 is wired to an LED and polls that endpoint. The ESP32

reads the state and lights the LED: idle, correct, or wrong. That is the

entire first-generation experience — and this Python repo is the complete

backend for it.



Doing this in simulation first means the wiring, the state machine, the

timing, and the message format are all validated \*\*before a single board is

fabricated\*\*. That leaves little room for error when the hardware actually

gets made, and it saves on production cost — an ESP32, an LED, and a few

resistors is a fraction of a tablet's price.



\### Long term — crumb 2.0 (physical device)



The second generation is a real board — ESP32 + camera chip + display — that

sits physically on the whiteboard and:



\- captures handwriting directly from the board (no Pygame needed),

\- renders a \*\*real-time mirror\*\* of what the child writes from the camera

&#x20; feed onto the whiteboard surface,

\- still reports the same `idle / correct / wrong` state to the parent app.



Validating the full digital version first — as we are doing here — means the

physical unit can be produced from a known-good specification rather than a

prototype-by-guesswork. That is the difference between a product that ships

on budget and one that doesn't.



\### Why this matters for South Africa



South African schools cannot afford to put a tablet in every child's hand,

and a tablet would not be the right answer anyway — handwriting is still how

children are taught to think, and screen-based learning replaces one weak

signal (no feedback) with another (endless distraction).



A cheap hardware crumb \*\*blends traditional handwriting with technology\*\*:

the child keeps writing on paper or on a real whiteboard, and the device

simply \*watches\* and gives one honest signal. The unit cost of a recycled

ESP32 plus a camera chip and an LED is a fraction of a tablet, which means a

school — or a single parent — can afford one per child for the first time.



\## A note for parents



We know you are tired. We know you are doing more than anyone sees. This app

does not ask you to add anything to your evening — it asks you to \*\*see one

thing that already happened\*\*: the moment your child got stuck, and the small

thing they need from you to move past it.



Your child will not remember the grade on a test. They will remember whether

someone was there when it was hard. The app makes sure you can be — \*\*from

anywhere, on any evening\*\*, with the exact words to say at the end of it.



No app can teach a child better than a human. But an app can tell you \*when\*

the human is needed. That is the whole point.



\## Beyond the classroom



The same loop — a camera reading handwriting on a whiteboard, a vision model

turning it into a real signal, and a simple output for the person who needs

it — applies well beyond education.



\- \*\*Factories and workshops\*\* — a cheap camera can read a whiteboard, a log

&#x20; sheet, or a handwritten machine status and turn it into real data in a

&#x20; dashboard. No new sensors, no re-wiring, no digital-first requirement.

\- \*\*Fast-moving meetings\*\* — a whiteboard full of notes, arrows, and sketches

&#x20; is scanned in real time and turned into a structured document and charts.

&#x20; The whiteboard stays the whiteboard; the output becomes a record.

\- \*\*Clinics and small offices\*\* — handwritten notes become structured data

&#x20; without a re-training programme.



The core insight is the same in every case: \*\*most professional knowledge is

still written by hand, and most of it is never digitised.\*\* A device that

watches a whiteboard and turns the writing into data — without forcing anyone

to change how they work — is useful far beyond the classroom.



\## Architecture



\- \*\*Child app\*\* — `interactive\_whiteboard\_prototype\_openrouter.py` (Pygame)

\- \*\*Backend\*\* — `whiteboard\_backend/` (FastAPI + SQLAlchemy + MySQL)

\- \*\*Parent dashboard\*\* — `whiteboard\_backend/parent\_dashboard.html` (HTML/JS)

\- \*\*Vision model\*\* — OpenRouter (`google/gemma-4-31b-it:free` or similar)

\- \*\*Crumb link\*\* — the tiny `status` endpoint (`idle` / `correct` / `wrong`)

&#x20; read by the simulated ESP32 inside crumb



\## Running it



1\. `git clone …`, create a virtualenv, `pip install -r requirements.txt`

2\. Create MySQL database `whiteboard\_app\_db`

3\. Set environment variables (below)

4\. Start backend:cd whiteboard\_backend

python -m uvicorn main:app --port 8000
5. Serve the dashboard:python -m http.server 8080

6\. Start the child app:python interactive\_whiteboard\_prototype\_openrouter.py



\## Environment variables



| Variable | Purpose |

|---|---|

| `OPENROUTER\_API\_KEY` | API key for the vision model |

| `SMTP\_USER` | Gmail address for sending expert emails |

| `SMTP\_PASS` | Gmail App Password |

| `PARENT\_EMAIL` | Where to send expert requests |

| `DATABASE\_URL` | MySQL connection string |



\## Status



\*\*Prototype.\*\* Working today:

\- child app → vision model → LED, database, dashboard, cry-for-help,

image-attached expert email;

\- status endpoint for the crumb simulator (in development alongside this

repo).



Future work:

\- Capacitor packaging for the parent app (push notifications via FCM),

\- Pygbag packaging for the child app (runs in a mobile browser),

\- in-app teacher marking (red-pen overlay on the captured image),

\- sign-in and multi-child accounts,

\- the crumb simulator wired to the real status endpoint,

\- then crumb 2.0 — ESP32 + camera + display as a physical unit.







