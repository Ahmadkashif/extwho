# extwho: spec

**User.** A developer whose tool, search or script meets files such as `.m`, `.pl` or `.v` and has to know the language.

**Core idea.** Compare the file with a word profile of each language that uses the ending. Name the closest one, show the words that decided, and give no answer when two are about as close.

## Criteria

1. It names the language for files with a shared ending, from the languages of that ending only.
2. Each answer comes with up to six clues and the line where each stands.
3. It gives no answer for empty, tiny, mixed or undecidable files, and names languages that share the ending but have no samples.
4. Words in comments don't count, and names of authors are kept out of the profiles.
5. It is measured on samples that were set aside and on files from another source, next to Linguist's own rules and two simple methods.
6. The program takes many files, gives JSON and an exit code, and the demo runs offline.

## Out of scope

Files without an ending or with a wrong one, several languages in one file, and languages without samples.
