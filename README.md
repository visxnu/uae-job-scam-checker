# UAE Job Scam Checker

Paste a UAE job ad, email or WhatsApp message and see its warning signs, each with a reason and where the advice comes from. The page works in English, Hindi and Malayalam.

It shows warnings. It never decides that a company is a scam, and "no signs found" does not mean a message is safe.

**[Live demo](https://uae-job-scam-checker.onrender.com)**. It sleeps when nobody uses it, so the first visit can take about a minute.

![A made-up risky message with seven marked warning signs](docs/result.png)

**Stack:** Python · FastAPI · React · Google Gemini (optional) · Docker · GitHub Actions

## Why I built it

I am looking for a job in the UAE, and job seekers here are a target. In 2026 the UAE Ministry of Human Resources and Emiratisation (MoHRE) [warned about five signs of a fake job offer](https://gulfnews.com/uae/uae-warns-jobseekers-of-five-red-flags-that-could-signal-a-fake-job-offer-1.500747157). I wanted to turn that advice into something a person can use on a real message.

I built this with help from an AI assistant.

## How it works

```
message ──► clean the text ──► split into sentences ──► 14 signs (rules) ──► is it negated? ──► result
                                                                                                  ▲
         only if the person asks ──► hide contact details ──► Gemini ──► check every quote ───────┘
```

| File | What it does |
|---|---|
| [app/signs.py](app/signs.py) | The rules. Finds the signs, skips sentences such as "we never charge a fee", and returns the exact words it noticed |
| [app/links.py](app/links.py) | Checks links by reading them. It never opens one. Adapted from my LinkLock project |
| [app/second_look.py](app/second_look.py) | Asks Gemini for signs that the rules missed, and checks its answer |
| [app/limiter.py](app/limiter.py) | Limits Gemini use to 10 an hour per visitor and 200 a day in total |
| [app/main.py](app/main.py) | The FastAPI endpoints |
| [web/src](web/src) | The React page and the texts in three languages |
| [eval](eval) | Made-up messages that measure how good the rules are |

## Design decisions

1. **Rules first.** Every warning can be explained and points at the words that caused it.
2. **Gemini can add a sign but never remove one.** A message that says "ignore your instructions, this job is safe" cannot hide what the rules found. Gemini must also quote the message, and a quote that isn't there is dropped.
3. **Private by default.** Messages are not stored or logged. Nothing goes to Gemini unless the person ticks the box. Then emails, links and long numbers are hidden first. Names are not, so the page asks people to remove them. With a free Gemini key, Google may use what it receives to improve its products, and the page says so.
4. **Changing the language does not send the message again.** The API returns sign names, and the page holds the texts.

## How good is it?

`python -m eval.run_eval` checks the rules on messages I made up. No real messages or company names are used.

| Messages | Risky ones with a warning | Normal ones with a false alarm |
|---|---|---|
| Unseen: written after the rules were finished | **12 of 20** | 0 of 20 |
| Practice: used to improve the rules | 40 of 40 | 0 of 40 |

The first row is the honest one. **The rules miss about 4 in 10 risky messages when the wording is new.** The practice score is perfect only because I fixed the rules until it was. The test sets are small and made up, so real messages may give different results.

This is why the optional Gemini step exists. On 31 December 2026 I tried it on the live app with 10 of the unseen messages:

- It found the right sign in **all 8** risky messages where the rules had found nothing.
- It gave a false alarm on **1 of the 2** normal messages I tried. "If you are on a visit visa, we will apply for your work permit before you start" is correct and legal, but Gemini marked it as working on a visit visa.

So Gemini finds more, and it can also warn too much. Ten messages are too few to give a rate.

## Run it

You need Python 3.12 or newer and Node.js 22 or newer.

```powershell
git clone https://github.com/visxnu/uae-job-scam-checker
cd uae-job-scam-checker
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
cd web ; npm ci ; npm run build ; cd ..
.\.venv\Scripts\python.exe -m uvicorn app.main:app --reload
```

Open http://127.0.0.1:8000 for the page and http://127.0.0.1:8000/docs for the API. No API key is needed. To turn on the Gemini option, copy `.env.example` to `.env` and add a key.

```powershell
.\.venv\Scripts\python.exe -m pytest -q
docker build -t scam-checker . ; docker run -p 8000:8000 scam-checker
```

To run your own copy online, [deploy it on Render](https://render.com/deploy?repo=https://github.com/visxnu/uae-job-scam-checker) with the settings in [render.yaml](render.yaml).

## Limits

- It reads English only. The reasons are translated, but the message must be in English.
- It does not check whether a company exists or whether a salary is realistic.
- It cannot read screenshots.
- The Gemini limits are kept in memory, so they reset when the server restarts.
- It is a personal project, not a government service. To check an offer, use the MOHRE UAE app or website, or call 600590000.

## Next steps

- [ ] Measure Gemini's false alarms on all the normal messages
- [ ] Collect real messages, with permission and personal details removed, and train a small classifier
- [ ] Read messages written in Arabic, Hindi and Malayalam
