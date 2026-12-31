# Status: done

- **Tests, from a clean copy:** `31 passed in 4.04s`
- **Demo:** `uv run extwho demo` (under 1 second, offline, same page from a clean copy)
- Run on 2026-12-31.

| Criterion | Evidence |
|---|---|
| 1. Names the language | `test_example_files`, `test_the_same_text_under_another_ending` |
| 2. Clues with lines | `test_clues_stand_where_they_say` |
| 3. Silent when unsure | `test_no_answer`, `test_languages_without_samples_are_named`; 17 of 22 samples in unknown languages got no answer |
| 4. Comments and names | `test_words_in_comments_are_ignored`, `test_profiles_hold_no_mail_addresses`, `scripts/build.py` |
| 5. Measured | samples set aside: 359 of 408 answered, 351 right; Rosetta Code: 3,295 of 4,634 answered, 3,176 right |
| 6. Program and demo | `test_program`, `test_demo` |

## Known gaps

- Scored twice: comment text and author names were taken out of the profiles after the first scoring (`study/first-*.json`).
- Forced to answer, it is only a little better than copying the most similar sample.
- Close relatives and very short files; files with a wrong ending can get a wrong answer.
- Common words from strings in the samples are in the profiles. Words that may be names were filtered by rule, not read one by one.
