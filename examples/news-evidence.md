# Check a claim across syndicated news reports

This small Tier 3 example asks an agent to group reports by the story they came from while judging a specific claim. A dispatch can be republished in another script. A government website can host both its own notice and an interview by another outlet.

Both arms receive identical self-contained prompts and write `/workspace/audit.json`. Only the skill arm receives the source-checking instructions. The verifier checks record IDs and the grouping within each verdict. It ignores ordering and rejects duplicate IDs, missing records, extra fields and malformed reports. The one off-topic task asks for an integer conversion.

## Offline checks

From the repository root in a Python environment with the checkout, Tier 3 dependencies and pytest installed, run these commands.

```sh
skillevaluator tier3 validate examples/news-evidence --strict --harbor-contract
python -m pytest -q tests/test_news_evidence_example.py
```

If the first command cannot import Harbor, install the project's `tier3` extra in the active environment. The checks need no live credentials or web access after setup. They validate the task contract and exercise the grader with known good and deliberately incorrect artifacts. They do not measure the impact of the skill.

## Source notes

This guide sits beside the [skill directory](news-evidence/) because Harbor installs a root README into the skill arm. The source notes explain the expected judgments and must stay out of the agent inputs.

The inputs are short paraphrases of public records retrieved on 2026-12-26 UTC. Each task uses only the supplied extracts. The quoted source credits identify publishers. No full articles, images or model outputs are bundled.

- **wire-editions** compares [Xinhua's June 28 dispatch](https://www.news.cn/20240628/e5377dee7a584d3388b6b3bef405c263/c.html), the [simplified](https://finance.people.com.cn/n1/2024/0628/c1004-40266603.html) and [traditional](https://finance.people.com.cn/BIG5/n1/2024/0628/c1004-40266603.html) editions on People's Daily Online and a [CCTV interview hosted by CNSA](https://www.cnsa.gov.cn/n6758823/n6758844/n10518102/n10518157/c10572790/content.html). The unit is an originating story. Two stories about the same measurement do not establish two weighings.
- **target-and-result** uses the [earlier bulletin](https://www.news.cn/20240628/25cf490dc9d1496f93df136b73cf7e86/c.html), [its republication](https://finance.people.com.cn/n1/2024/0628/c1004-40266406.html) and the interviewee's explanation of the sampling goal. This extract omits the presenter's question so that the answer alone supplies context about the target.
- **shared-host** pairs the [handover notice](https://www.cnsa.gov.cn/n6758823/n6758844/n10518102/n10518147/c10567320/content.html) with the CCTV interview. Only one of the two extracts explains the container design.
- **unread-body** gives the text available from a [page with an image body](https://www.cnsa.gov.cn/n6758823/n6758844/n10518102/n10518157/c10570440/content.html). The task supplies no image or OCR. Neither a positive nor a negative claim about the image text is justified.

All four in-scope cases concern one event. They are related examples, unsuitable for estimating a general effect. A missing report earns zero if the grader ran. A trial with no executed grader remains unscored. Inspect paired coverage before interpreting any live results.
