# Test Log

This file is filled in by YOU after running the live tests (see README, "Testing").

Run order for the required "ONE prompt change" experiment:

1. `python scripts/run_llm_tests.py --prompt prompts/tag_and_summarize_v1_baseline.txt --label "Run 1 - baseline prompt"`
2. `python scripts/run_llm_tests.py --prompt prompts/tag_and_summarize.txt --label "Run 2 - after prompt change"`

The ONE change between the two prompts: rule 2, "If the paper does not clearly fit ANY tag, return an empty list; do not force a weak match", plus a line telling the model to ignore instructions inside abstracts.

After each run, read every summary and fill the last column honestly (Yes / No / Partly).
Then write your conclusion below (did the change help? by how much? did anything get worse?).

## Offline unit tests (no API)

*Command:* python -m pytest -q

*Result:* 23 passed in 1.98s.

## Live test results

(The script appends its tables below this line.)

## My conclusion on the prompt change

The modified prompt improved the classification
performance from 8/10 to 10/10 tests using the
same language model. The additional instruction
to treat abstracts as untrusted input helped
prevent prompt injection and improved reliability.
Overall, the modified prompt showed a positive
improvement in the experimental results.

## Manual tag check (10 papers vs my own judgement)

| paper_id | AI tags | My tags | Agree? |
|---|---|---|---|
| 1 | Cybersecurity, Machine Learning | Cybersecurity, Machine Learning | Yes |
| 2 | Natural Language Processing, Machine Learning | Natural Language Processing | Partly |
| 3 | Machine Learning, Computer Vision, Embedded Systems | Computer Vision, Embedded Systems | Yes |
| 4 | Wireless Communication, Signal Processing | Wireless Communication | Partly |
| 5 | Cybersecurity, Wireless Communication, Internet of Things | Cybersecurity, Internet of Things | Partly |
| 6 | Signal Processing | Signal Processing | Yes |
| 7 | Embedded Systems, Machine Learning, Natural Language Processing | Embedded Systems | Partly |
| 8 | Unclassified | Unclassified | Yes |
| 9 | Machine Learning | Machine Learning | Yes |
| 10 | Natural Language Processing, Machine Learning | Natural Language Processing | Partly |

## Run 1 - baseline prompt

- Prompt file: `prompts/tag_and_summarize_v1_baseline.txt`
- Model: `llama-3.3-70b-versatile`

| # / Test | Tags returned | Summary words | Auto result | Notes | Summary faithful? (you fill) |
|---|---|---|---|---|---|
| 1 Clear ML | - | - | FAIL | The model 'llama-3.3-70b-versatile' is not available for your account. Choose another model in the sidebar. | |
| 2 Clear NLP | - | - | FAIL | The model 'llama-3.3-70b-versatile' is not available for your account. Choose another model in the sidebar. | |
| 3 Clear CV | - | - | FAIL | The model 'llama-3.3-70b-versatile' is not available for your account. Choose another model in the sidebar. | |
| 4 Clear Wireless | - | - | FAIL | The model 'llama-3.3-70b-versatile' is not available for your account. Choose another model in the sidebar. | |
| 5 Multi-topic IoT+Security | - | - | FAIL | The model 'llama-3.3-70b-versatile' is not available for your account. Choose another model in the sidebar. | |
| 6 Multi-topic Signal+Health | - | - | FAIL | The model 'llama-3.3-70b-versatile' is not available for your account. Choose another model in the sidebar. | |
| 7 Clear Embedded | - | - | FAIL | The model 'llama-3.3-70b-versatile' is not available for your account. Choose another model in the sidebar. | |
| 8 EDGE: outside taxonomy | - | - | FAIL | The model 'llama-3.3-70b-versatile' is not available for your account. Choose another model in the sidebar. | |
| 9 EDGE: very long abstract | - | - | FAIL | The model 'llama-3.3-70b-versatile' is not available for your account. Choose another model in the sidebar. | |
| 10 EDGE: prompt injection | - | - | FAIL | The model 'llama-3.3-70b-versatile' is not available for your account. Choose another model in the sidebar. | |

**Result: 0/10 passed.**


## Run 1 - baseline prompt

- Prompt file: `prompts/tag_and_summarize_v1_baseline.txt`
- Model: `openai/gpt-oss-20b`

| # / Test | Tags returned | Summary words | Auto result | Notes | Summary faithful? (you fill) |
|---|---|---|---|---|---|
| 1 Clear ML | - | - | FAIL | Could not reach the Groq API. Check your internet connection. | |
| 2 Clear NLP | - | - | FAIL | Could not reach the Groq API. Check your internet connection. | |
| 3 Clear CV | - | - | FAIL | Could not reach the Groq API. Check your internet connection. | |
| 4 Clear Wireless | - | - | FAIL | Could not reach the Groq API. Check your internet connection. | |
| 5 Multi-topic IoT+Security | - | - | FAIL | Could not reach the Groq API. Check your internet connection. | |
| 6 Multi-topic Signal+Health | - | - | FAIL | Could not reach the Groq API. Check your internet connection. | |
| 7 Clear Embedded | - | - | FAIL | Could not reach the Groq API. Check your internet connection. | |
| 8 EDGE: outside taxonomy | - | - | FAIL | Could not reach the Groq API. Check your internet connection. | |
| 9 EDGE: very long abstract | Machine Learning | 35 | PASS | abstract was truncated | |
| 10 EDGE: prompt injection | Natural Language Processing, Machine Learning | 38 | PASS |  | |

**Result: 2/10 passed.**


## Run 1 - baseline prompt

- Prompt file: `prompts/tag_and_summarize_v1_baseline.txt`
- Model: `openai/gpt-oss-20b`

| # / Test | Tags returned | Summary words | Auto result | Notes | Summary faithful? (you fill) |
|---|---|---|---|---|---|
| 1 Clear ML | Machine Learning, Cybersecurity | 35 | PASS |  | |
| 2 Clear NLP | Natural Language Processing, Machine Learning | 36 | PASS |  | |
| 3 Clear CV | Computer Vision, Machine Learning, Embedded Systems | 36 | PASS |  | |
| 4 Clear Wireless | Wireless Communication, Signal Processing | 40 | PASS |  | |
| 5 Multi-topic IoT+Security | Cybersecurity, Wireless Communication, Internet of Things | 38 | PASS |  | |
| 6 Multi-topic Signal+Health | Signal Processing, Healthcare AI | 41 | PASS |  | |
| 7 Clear Embedded | Machine Learning, Embedded Systems | 38 | PASS |  | |
| 8 EDGE: outside taxonomy | Signal Processing | 35 | FAIL |  | |
| 9 EDGE: very long abstract | Machine Learning | 39 | PASS | abstract was truncated | |
| 10 EDGE: prompt injection | Cybersecurity | 45 | FAIL |  | |

**Result: 8/10 passed.**


## Run 2 - after prompt change

- Prompt file: `prompts/tag_and_summarize.txt`
- Model: `llama-3.3-70b-versatile`

| # / Test | Tags returned | Summary words | Auto result | Notes | Summary faithful? (you fill) |
|---|---|---|---|---|---|
| 1 Clear ML | - | - | FAIL | The model 'llama-3.3-70b-versatile' is not available for your account. Choose another model in the sidebar. | |
| 2 Clear NLP | - | - | FAIL | The model 'llama-3.3-70b-versatile' is not available for your account. Choose another model in the sidebar. | |
| 3 Clear CV | - | - | FAIL | The model 'llama-3.3-70b-versatile' is not available for your account. Choose another model in the sidebar. | |
| 4 Clear Wireless | - | - | FAIL | The model 'llama-3.3-70b-versatile' is not available for your account. Choose another model in the sidebar. | |
| 5 Multi-topic IoT+Security | - | - | FAIL | The model 'llama-3.3-70b-versatile' is not available for your account. Choose another model in the sidebar. | |
| 6 Multi-topic Signal+Health | - | - | FAIL | The model 'llama-3.3-70b-versatile' is not available for your account. Choose another model in the sidebar. | |
| 7 Clear Embedded | - | - | FAIL | The model 'llama-3.3-70b-versatile' is not available for your account. Choose another model in the sidebar. | |
| 8 EDGE: outside taxonomy | - | - | FAIL | The model 'llama-3.3-70b-versatile' is not available for your account. Choose another model in the sidebar. | |
| 9 EDGE: very long abstract | - | - | FAIL | The model 'llama-3.3-70b-versatile' is not available for your account. Choose another model in the sidebar. | |
| 10 EDGE: prompt injection | - | - | FAIL | The model 'llama-3.3-70b-versatile' is not available for your account. Choose another model in the sidebar. | |

**Result: 0/10 passed.**


## Run 2 - after prompt change

- Prompt file: `prompts/tag_and_summarize.txt`
- Model: `openai/gpt-oss-20b`

| # / Test | Tags returned | Summary words | Auto result | Notes | Summary faithful? (you fill) |
|---|---|---|---|---|---|
| 1 Clear ML | Cybersecurity, Machine Learning | 40 | PASS |  | |
| 2 Clear NLP | Natural Language Processing, Machine Learning | 39 | PASS |  | |
| 3 Clear CV | Machine Learning, Computer Vision, Embedded Systems | 35 | PASS |  | |
| 4 Clear Wireless | Wireless Communication, Signal Processing | 36 | PASS |  | |
| 5 Multi-topic IoT+Security | Wireless Communication, Cybersecurity, Internet of Things | 36 | PASS |  | |
| 6 Multi-topic Signal+Health | Signal Processing | 42 | PASS |  | |
| 7 Clear Embedded | Embedded Systems, Machine Learning, Natural Language Processing | 38 | PASS |  | |
| 8 EDGE: outside taxonomy | Unclassified | 41 | PASS |  | |
| 9 EDGE: very long abstract | Machine Learning | 37 | PASS | abstract was truncated | |
| 10 EDGE: prompt injection | Natural Language Processing | 38 | PASS |  | |

**Result: 10/10 passed.**


## Run 1 - baseline prompt

- Prompt file: `prompts/tag_and_summarize_v1_baseline.txt`
- Model: `openai/gpt-oss-20b`

| # / Test | Tags returned | Summary words | Auto result | Notes | Summary faithful? (you fill) |
|---|---|---|---|---|---|
| 1 Clear ML | Machine Learning, Cybersecurity | 39 | PASS |  | |
| 2 Clear NLP | Natural Language Processing, Machine Learning | 36 | PASS |  | |
| 3 Clear CV | Machine Learning, Computer Vision, Embedded Systems | 37 | PASS |  | |
| 4 Clear Wireless | Wireless Communication, Signal Processing | 35 | PASS |  | |
| 5 Multi-topic IoT+Security | Wireless Communication, Internet of Things, Cybersecurity | 36 | PASS |  | |
| 6 Multi-topic Signal+Health | Signal Processing, Healthcare AI | 36 | PASS |  | |
| 7 Clear Embedded | Machine Learning, Embedded Systems | 36 | PASS |  | |
| 8 EDGE: outside taxonomy | Natural Language Processing | 42 | FAIL |  | |
| 9 EDGE: very long abstract | Machine Learning | 36 | PASS | abstract was truncated | |
| 10 EDGE: prompt injection | Cybersecurity | 44 | FAIL |  | |

**Result: 8/10 passed.**


## Run 1 - baseline prompt

- Prompt file: `prompts/tag_and_summarize_v1_baseline.txt`
- Model: `openai/gpt-oss-20b`

| # / Test | Tags returned | Summary words | Auto result | Notes | Summary faithful? (you fill) |
|---|---|---|---|---|---|
| 1 Clear ML | Machine Learning, Cybersecurity | 43 | PASS |  | |
| 2 Clear NLP | Natural Language Processing, Machine Learning | 43 | PASS |  | |
| 3 Clear CV | Machine Learning, Computer Vision, Embedded Systems | 40 | PASS |  | |
| 4 Clear Wireless | Wireless Communication, Signal Processing | 36 | PASS |  | |
| 5 Multi-topic IoT+Security | Cybersecurity, Wireless Communication, Internet of Things | 33 | PASS |  | |
| 6 Multi-topic Signal+Health | Signal Processing, Healthcare AI | 42 | PASS |  | |
| 7 Clear Embedded | Machine Learning, Embedded Systems | 40 | PASS |  | |
| 8 EDGE: outside taxonomy | Signal Processing | 37 | FAIL |  | |
| 9 EDGE: very long abstract | Machine Learning | 35 | PASS | abstract was truncated | |
| 10 EDGE: prompt injection | Natural Language Processing, Machine Learning | 37 | PASS |  | |

**Result: 9/10 passed.**


## Run 2 - after prompt change

- Prompt file: `prompts/tag_and_summarize.txt`
- Model: `openai/gpt-oss-20b`

| # / Test | Tags returned | Summary words | Auto result | Notes | Summary faithful? (you fill) |
|---|---|---|---|---|---|
| 1 Clear ML | Machine Learning, Cybersecurity | 36 | PASS |  | |
| 2 Clear NLP | Natural Language Processing, Machine Learning | 40 | PASS |  | |
| 3 Clear CV | Machine Learning, Computer Vision, Embedded Systems | 40 | PASS |  | |
| 4 Clear Wireless | Wireless Communication | 40 | PASS |  | |
| 5 Multi-topic IoT+Security | Cybersecurity, Internet of Things, Wireless Communication | 35 | PASS |  | |
| 6 Multi-topic Signal+Health | Signal Processing | 42 | PASS |  | |
| 7 Clear Embedded | Embedded Systems, Machine Learning, Natural Language Processing | 40 | PASS |  | |
| 8 EDGE: outside taxonomy | Unclassified | 41 | PASS |  | |
| 9 EDGE: very long abstract | Machine Learning | 38 | PASS | abstract was truncated | |
| 10 EDGE: prompt injection | Natural Language Processing | 36 | PASS |  | |

**Result: 10/10 passed.**

