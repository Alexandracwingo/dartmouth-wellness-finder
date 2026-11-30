# Dartmouth Wellness Resource Finder

Students in distress rarely search for "Counseling Center." They type things like *"I'm so stressed about midterms I can't sleep"* or *"I need to get away from campus."* This project matches what a student actually says to the Dartmouth resources that can help. It uses **InterSystems IRIS Vector Search** and a small open-source language model. If a message suggests the student may be in danger, crisis resources are always shown.

![Web interface](screenshots/web.png)

**Stack:** InterSystems IRIS Community Edition (Docker) · Python · IRIS DB-API driver · sentence-transformers (`all-MiniLM-L6-v2`) · SQL (`VECTOR`, `TO_VECTOR`, `VECTOR_COSINE`) · Streamlit

## How it works

1. `load_data.py` reads 20+ Dartmouth resources from `data/resources.csv`. It turns each description into a 384-number embedding that captures its meaning, then stores the text and vector together in an IRIS table.
2. `search.py` embeds the student's question the same way. It asks IRIS, in plain SQL, for the resources whose vectors are most similar (cosine similarity).
3. An optional category filter adds a normal SQL `WHERE` clause to the vector search. This "hybrid" search combines AI similarity and ordinary database queries in one place.
4. `app.py` is a Streamlit web page on top of the same search.
5. A safety check shows the 988 Suicide & Crisis Lifeline whenever a query contains crisis language, regardless of the similarity scores.

## Testing and results

I tested the finder with 12 realistic student questions. For each one, I judged whether the top result was a resource I would actually point a friend to.

| | Top result was a good fit |
|---|---|
| First version | 9 of 12 |
| After rewriting descriptions in students' own words ("failing chemistry," "get away from campus," "feel out of place") | 11 of 12 |

What I learned:

- **Wording matters more than the model.** "Failing chemistry" went from a near-random guess (similarity 0.10) to Peer Tutoring once that description named specific classes. "I need to get away from campus" moved from the Dean's Office to Outdoor Club Trips.
- **Long descriptions dilute themselves.** Each resource is a single vector, roughly an average of everything in its description. Adding more keywords eventually stops helping, because each topic gets a smaller share.
- **Some misses are gaps, not bugs.** The remaining miss, "I'm so stressed I can't sleep," has no strong match at Dartmouth. There is no dedicated sleep program, and counseling appointments can take weeks. Low scores like that can show where campus support is thin. Some questions also have no single right answer: for "I feel like the only person like me here," MOSAIC and the affinity Living Learning Communities are both reasonable.

**Next steps:** store several example questions per resource and match against each one; test on new questions I didn't tune against; show a "low confidence" note when the best score is weak.

## Setup

**You need:** [Docker Desktop](https://www.docker.com/products/docker-desktop/) (running) and Python 3.11 or 3.12.

```bash
# 1. Start IRIS
docker compose up -d

# 2. Python environment
python3.12 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

# 3. Log in (the first time, change the _SYSTEM password from SYS in the
#    Management Portal: http://localhost:52773/csp/sys/UtilHome.csp)
export IRIS_USERNAME=_SYSTEM
export IRIS_PASSWORD=<your new password>

# 4. Load data and search
python load_data.py
python search.py "I'm failing chemistry"
streamlit run app.py
```

![Terminal search](screenshots/terminal.png)

## Data

All resource information is public and was gathered from Dartmouth's websites in November 2026. Hours and contact details may change. No student data is used.

*This is a student project, not a substitute for professional help. In an emergency, call 911, or call or text 988.*
