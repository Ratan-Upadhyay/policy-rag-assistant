# Company Policy Assistant (RAG)

![CI](https://github.com/Ratan-Upadhyay/policy-rag-assistant/actions/workflows/ci.yml/badge.svg)

Employees ask in their own words. The assistant answers **only from the company policies**, names the source, and says so when the policies have no answer.

![Two answers with their source, and one refusal](images/app.png)

> The six policies belong to a made-up company.

## Results

| Question set | Right section first | Correct answer | Correct refusal |
|---|---|---|---|
| Development, 26 questions | 100% | 100% | 80% |
| **New, 16 questions** | **83%** | **83%** | **100%** |

The search was tuned on the development questions, so the second row is the fair one. The new questions were written after the search was finished. Both misses are about words: "small town" and "notebook" do not appear in the policies. A search by meaning (embeddings) is the next step.

## How it works

```mermaid
flowchart LR
    Q[Question] --> R[Remove personal data]
    R --> S[BM25 search]
    P[(Policies)] --> S
    S -- nothing good --> N[Refuse: ask HR]
    S -- top 3 sections --> W[Write the answer]
    W --> C[Answer with source]
```

- **One section, one chunk.** The document and section titles stay with the text, because they carry the topic.
- **Privacy.** Email, phone, PAN and Aadhaar numbers are removed before the text goes anywhere. Names are not detected.
- **Two safety nets.** A weak search result is refused. If Claude writes the answer, a source that was not in the search result is refused too.

## Run it

```bash
python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
streamlit run app.py
```

Without a key, the app shows the text of the best section. To use Claude, set a key, then turn on the switch in the app:

```bash
export ANTHROPIC_API_KEY=...
```

The Claude step is covered by tests with a stand-in for the network call. It has not been measured with the live model yet.

| Command | Use |
|---|---|
| `python -m assistant.evaluate` | Measure both question sets and list the mistakes |
| `pip install -r requirements-dev.txt && python -m pytest` | Run the tests |
